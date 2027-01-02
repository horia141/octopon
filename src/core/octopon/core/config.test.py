"""Tests for how ThoughtForge configures the framework."""

import dataclasses
import os
import sys
from collections.abc import AsyncGenerator, AsyncIterator
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import octopon.core
import pytest
from jupiter.framework import run as framework_run
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.errors import InputValidationError
from jupiter.framework.mutation_inovcation.invocation_record import (
    MutationInvocationRecord,
)
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.run.agent.options import AgentOptions
from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.run.run import Run
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.telemetry.log_context import LogIdentity
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from jupiter.framework.use_case import (
    UnavailableForContextError,
    mutation_use_case,
    readonly_use_case,
)
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from jupiter.framework.value import CompositeValue, EnumValue, value
from octopon.core import config
from octopon.core.app import (
    AppComponent,
    AppCore,
    AppDistribution,
    AppPlatform,
    AppShell,
    AppVersion,
)
from octopon.core.backend_blend import (
    OctoponAgentBackend,
    OctoponAuthProvider,
    OctoponEmailVerificationStrategy,
    OctoponNotificationsBackend,
)
from octopon.core.common.email_address import EmailAddress
from octopon.core.config import (
    OctoponBackgroundMutationContext,
    OctoponBackgroundMutationUseCase,
    OctoponComponentProperties,
    OctoponGlobalProperties,
    OctoponGuestMutationContext,
    OctoponGuestMutationUseCase,
    OctoponGuestReadonlyContext,
    OctoponGuestReadonlyUseCase,
    OctoponLoggedInMutationContext,
    OctoponLoggedInMutationUseCase,
    OctoponLoggedInReadonlyContext,
    OctoponLoggedInReadonlyUseCase,
    OctoponLoggedInStreamingUseCase,
    OctoponOrganisationAgentUseCase,
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponOrganisationMutationUseCase,
    OctoponOrganisationReadonlyContext,
    OctoponOrganisationReadonlyUseCase,
    OctoponOrganisationStreamingUseCase,
    OctoponPorts,
    OctoponTransactionalLoggedInMutationUseCase,
    OctoponTransactionalLoggedInReadOnlyUseCase,
    OctoponTransactionalOrganisationMutationUseCase,
    OctoponTransactionalOrganisationReadOnlyUseCase,
    build_global_properties,
    load_config_project_env,
)
from octopon.core.env import Env
from octopon.core.instance import Instance
from octopon.core.testing.config import (
    make_component_properties,
    make_global_properties,
)
from octopon.core.testing.world import WITH_GOOGLE_APPLE, MakeWorld, World
from octopon.core.universe import Universe
from octopon.core.users.root import UserEmailNotVerifiedError, UserNotFoundError
from octopon.core.users.sub.organisation.root import (
    Organisation,
    OrganisationNotFoundError,
)
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.root import Membership

_CRON = OctoponComponentProperties.for_cron(
    AppComponent("CleanUp"), AppVersion("1.0.0")
)


@pytest.mark.parametrize(
    ("only_for", "excluded", "allowed"),
    [
        (None, None, True),
        ([Env.LOCAL, Env.STAGING], None, True),
        ([Env.PRODUCTION], None, False),
        (None, [Env.PRODUCTION, Env.STAGING], True),
        (None, [Env.PRODUCTION, Env.LOCAL], False),
        ([Env.LOCAL], [Env.LOCAL], False),
    ],
)
def test_allows_what_is_for_its_environment(
    only_for: list[EnumValue] | None, excluded: list[EnumValue] | None, allowed: bool
) -> None:
    """And what does not say what it is for."""
    assert make_global_properties().allows(only_for, excluded) == allowed


@pytest.mark.parametrize(
    ("core", "allowed"), [(AppCore.WEBUI, True), (AppCore.API, False)]
)
def test_allows_what_is_for_the_app(core: AppCore, allowed: bool) -> None:
    """Which is one of those it is for, and not one that it is not for."""
    app = make_component_properties(core)
    assert app.allows([AppCore.WEBUI], None) == allowed
    assert app.allows(None, [AppCore.API]) == allowed


@pytest.mark.parametrize("backend", OctoponNotificationsBackend)
def test_allows_what_is_for_its_notifications(
    backend: OctoponNotificationsBackend,
) -> None:
    """Which is only there if it sends any."""
    properties = make_global_properties(notifications_backend=backend)
    push = OctoponNotificationsBackend.PUSH
    assert properties.allows([push], None) == (backend == push)


def test_everything_an_app_is_can_be_asked_for() -> None:
    """Each has to be right."""
    app = make_component_properties()
    assert app.allows(
        [AppShell.BROWSER, AppPlatform.DESKTOP_MACOS, AppDistribution.WEB],
        [AppShell.API, AppPlatform.MOBILE_IOS, AppDistribution.API],
    )
    assert not app.allows([AppShell.BROWSER, AppPlatform.MOBILE_IOS], None)


def test_a_cron_is_no_app() -> None:
    """So what is only for some app is not for it, and nothing leaves it out."""
    assert not _CRON.allows([AppCore.WEBUI], None)
    assert _CRON.allows(None, [AppCore.WEBUI])
    with pytest.raises(Exception, match="App component cannot be used for cron"):
        OctoponComponentProperties.for_cron(AppComponent.app(), AppVersion("1.0.0"))


def test_what_is_not_known_cannot_be_asked_for() -> None:
    """The deployment does not know the app, and the app does not know the deployment."""
    with pytest.raises(Exception, match="Invalid filter type"):
        make_global_properties().allows([AppCore.WEBUI], None)
    with pytest.raises(Exception, match="Invalid filter type"):
        make_component_properties().allows(None, [Env.LOCAL])


def test_history_says_what_a_change_came_from() -> None:
    """All of what the app is, or only which cron."""
    assert (
        make_component_properties().as_event_source()
        == "App:webui:browser:desktop-macos:web@1.2.3"
    )
    assert _CRON.as_event_source() == "CleanUp@1.0.0"


@pytest.fixture()
def code(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The folder of some code, with a Config.global a few folders up from it.

    What gets read goes into an environment that is thrown away.
    """
    monkeypatch.setattr(os, "environ", os.environ.copy())
    for name in (
        *("PUBLIC_NAME", "DESCRIPTION", "UNIVERSE", "ENV", "INSTANCE", "VERSION"),
        *(
            "AUTH_PROVIDER",
            "EMAIL_VERIFICATION_STRATEGY",
            "NOTIFICATIONS",
            "AGENT",
            "QUICK_EDIT_COST_LIMIT_USD",
            "OWN",
            "KEY",
        ),
    ):
        os.environ.pop(name, None)
    (tmp_path / "Config.global").write_text(
        'PUBLIC_NAME=ThoughtForge\nDESCRIPTION="A tool"\nUNIVERSE=dev\n'
        "ENV=local\nINSTANCE=TO-FILL\nVERSION=1.2.3\nAUTH_PROVIDER=local\n"
        "EMAIL_VERIFICATION_STRATEGY=verify\nNOTIFICATIONS=push\n"
        "AGENT=pretend\nQUICK_EDIT_COST_LIMIT_USD=2.5\n"
    )
    folder = tmp_path / "program/code"
    folder.mkdir(parents=True)
    monkeypatch.setattr(config, "__file__", str(folder / "config.py"))
    return folder


def test_the_global_properties_are_what_the_config_says(code: Path) -> None:
    """Unless it is set to something else already."""
    os.environ["INSTANCE"] = "mine"
    assert build_global_properties() == OctoponGlobalProperties(
        public_name="ThoughtForge",
        description="A tool",
        universe=Universe("dev"),
        env=Env.LOCAL,
        instance=Instance("mine"),
        version=AppVersion("1.2.3"),
        auth_provider=OctoponAuthProvider.LOCAL,
        email_verification_strategy=OctoponEmailVerificationStrategy.VERIFY,
        notifications_backend=OctoponNotificationsBackend.PUSH,
        agent_backend=OctoponAgentBackend.PRETEND,
        quick_edit_cost_limit_usd=2.5,
    )


async def test_only_a_program_that_is_made_to_gets_to_the_source_of_apps(
    world: World,
) -> None:
    """And to what they are made from."""
    assert world.ports.need_app_source() is world.ports.app_source
    assert world.ports.need_app_templates() is world.ports.app_templates
    without = dataclasses.replace(world.ports, app_source=None, app_templates=None)
    with pytest.raises(Exception, match="does not get to the source of apps"):
        without.need_app_source()
    with pytest.raises(Exception, match="does not make apps"):
        without.need_app_templates()


async def test_only_an_instance_that_has_google_asks_it(world: World) -> None:
    """And only a program that is made to."""
    assert (
        world.ports.google_oauth_client_if_on(WITH_GOOGLE_APPLE)
        is world.ports.google_oauth_client
    )
    with pytest.raises(InputValidationError, match="Nobody signs in with Google"):
        world.ports.google_oauth_client_if_on(world.global_properties)
    without = dataclasses.replace(world.ports, google_oauth_client=None)
    with pytest.raises(Exception, match="does not talk to Google"):
        without.google_oauth_client_if_on(WITH_GOOGLE_APPLE)


async def test_only_an_instance_that_has_apple_asks_it(world: World) -> None:
    """As for Google."""
    assert (
        world.ports.apple_oauth_client_if_on(WITH_GOOGLE_APPLE)
        is world.ports.apple_oauth_client
    )
    with pytest.raises(InputValidationError, match="Nobody signs in with Apple"):
        world.ports.apple_oauth_client_if_on(world.global_properties)
    without = dataclasses.replace(world.ports, apple_oauth_client=None)
    with pytest.raises(Exception, match="does not talk to Apple"):
        without.apple_oauth_client_if_on(WITH_GOOGLE_APPLE)


def test_a_program_has_a_config_of_its_own(code: Path) -> None:
    """In which a key is a fake one, and what is set already wins."""
    project = code / "Config.project"
    project.write_text("OWN=1\nKEY=FAKEFAKE\n")
    os.environ["OWN"] = "2"
    load_config_project_env(project)
    assert os.environ["OWN"] == "2"
    assert os.environ["KEY"] == "FAKEFAKE"


def test_a_real_key_wins_over_the_fake_one(code: Path) -> None:
    """From the file next to it."""
    project = code / "Config.project"
    project.write_text("OWN=1\nKEY=FAKEFAKE\n")
    (code / "Config.project.secret").write_text("KEY=real\n")
    load_config_project_env(project)
    assert os.environ["OWN"] == "1"
    assert os.environ["KEY"] == "real"


@use_case_args
class _WhoArgs(UseCaseArgsBase):
    """Nothing."""


@use_case_result
class _WhoResult(UseCaseResultBase):
    """Who it was done for."""

    who: str


class _GuestMutationUseCase(OctoponGuestMutationUseCase[_WhoArgs, _WhoResult]):
    async def _execute(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponGuestMutationContext,
        args: _WhoArgs,
    ) -> _WhoResult:
        return _WhoResult(context.as_str())


class _GuestReadonlyUseCase(OctoponGuestReadonlyUseCase[_WhoArgs, _WhoResult]):
    async def _execute(
        self, context: OctoponGuestReadonlyContext, args: _WhoArgs
    ) -> _WhoResult:
        return _WhoResult(context.as_str())


class _GuestTokenUseCase(OctoponGuestReadonlyUseCase[_WhoArgs, _WhoResult]):
    async def _execute(
        self, context: OctoponGuestReadonlyContext, args: _WhoArgs
    ) -> _WhoResult:
        assert context.auth_token
        return _WhoResult(str(context.auth_token.user_ref_id))


class _LoggedInMutationUseCase(OctoponLoggedInMutationUseCase[_WhoArgs, _WhoResult]):
    async def _perform_mutation(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: _WhoArgs,
    ) -> _WhoResult:
        return _WhoResult(context.as_str())


class _TransactionalMutationUseCase(
    OctoponTransactionalLoggedInMutationUseCase[_WhoArgs, _WhoResult]
):
    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: _WhoArgs,
    ) -> _WhoResult:
        return _WhoResult(context.as_str())


class _LoggedInReadonlyUseCase(OctoponLoggedInReadonlyUseCase[_WhoArgs, _WhoResult]):
    async def _execute(
        self, context: OctoponLoggedInReadonlyContext, args: _WhoArgs
    ) -> _WhoResult:
        return _WhoResult(context.as_str())


class _TransactionalReadonlyUseCase(
    OctoponTransactionalLoggedInReadOnlyUseCase[_WhoArgs, _WhoResult]
):
    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponLoggedInReadonlyContext,
        args: _WhoArgs,
    ) -> _WhoResult:
        return _WhoResult(context.as_str())


@use_case_args
class _WhereArgs(OctoponOrganisationArgs):
    """Which organisation."""


class _OrganisationMutationUseCase(
    OctoponOrganisationMutationUseCase[_WhereArgs, _WhoResult]
):
    async def _perform_mutation(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: _WhereArgs,
    ) -> _WhoResult:
        return _WhoResult(context.as_str())


class _TransactionalOrganisationMutationUseCase(
    OctoponTransactionalOrganisationMutationUseCase[_WhereArgs, _WhoResult]
):
    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: _WhereArgs,
    ) -> _WhoResult:
        return _WhoResult(context.as_str())


class _OrganisationReadonlyUseCase(
    OctoponOrganisationReadonlyUseCase[_WhereArgs, _WhoResult]
):
    async def _execute(
        self, context: OctoponOrganisationReadonlyContext, args: _WhereArgs
    ) -> _WhoResult:
        return _WhoResult(context.as_str())


class _TransactionalOrganisationReadonlyUseCase(
    OctoponTransactionalOrganisationReadOnlyUseCase[_WhereArgs, _WhoResult]
):
    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponOrganisationReadonlyContext,
        args: _WhereArgs,
    ) -> _WhoResult:
        return _WhoResult(context.as_str())


@mutation_use_case(OrganisationRole.OWNER)
class _OwnerMutationUseCase(_OrganisationMutationUseCase):
    """Only for owners."""


@readonly_use_case([OrganisationRole.MEMBER, OrganisationRole.OWNER])
class _OwnerReadonlyUseCase(_OrganisationReadonlyUseCase):
    """Only for owners too, who are the ones that have both."""


class _LoggedInStreamingUseCase(OctoponLoggedInStreamingUseCase[_WhoArgs, _WhoResult]):
    async def _perform_stream(
        self, context: OctoponLoggedInReadonlyContext, args: _WhoArgs
    ) -> AsyncGenerator[_WhoResult, None]:
        yield _WhoResult(context.as_str())
        yield _WhoResult("more")

    def get_place(self, result: _WhoResult) -> str | None:
        return None


class _OrganisationStreamingUseCase(
    OctoponOrganisationStreamingUseCase[_WhereArgs, _WhoResult]
):
    async def _perform_stream(
        self, context: OctoponOrganisationReadonlyContext, args: _WhereArgs
    ) -> AsyncGenerator[_WhoResult, None]:
        yield _WhoResult(context.as_str())
        yield _WhoResult("more")

    def get_place(self, result: _WhoResult) -> str | None:
        return None


@value
class _Brief(CompositeValue):
    """What an agent gets."""

    wish: str


class _OrganisationAgentUseCase(
    OctoponOrganisationAgentUseCase[_WhereArgs, _Brief, _Brief]
):
    def get_cost_limit_usd(self) -> float:
        return 5

    async def prepare(
        self,
        uow: DomainUnitOfWork,
        context: OctoponOrganisationMutationContext,
        args: _WhereArgs,
        run_ref_id: EntityId,
    ) -> _Brief:
        return _Brief(f"{run_ref_id} for {context.as_str()}")

    @staticmethod
    def options(brief: _Brief, folder: Path) -> AgentOptions:
        raise NotImplementedError

    @staticmethod
    def first_prompt(brief: _Brief) -> str:
        raise NotImplementedError

    @staticmethod
    async def collect(brief: _Brief, outcome: AgentOutcome, folder: Path) -> _Brief:
        raise NotImplementedError

    @staticmethod
    async def apply(
        ports: OctoponPorts,
        uow: DomainUnitOfWork,
        ctx: DomainContext,
        brief: _Brief,
        result: _Brief,
    ) -> None:
        raise NotImplementedError


class _CleanUpUseCase(OctoponBackgroundMutationUseCase[_WhoArgs, _WhoResult]):
    async def _execute(
        self, context: OctoponBackgroundMutationContext, args: _WhoArgs
    ) -> _WhoResult:
        return _WhoResult(context.as_str())


# The name of a cron comes from its class, and has to start with a capital.
_CleanUpUseCase.__name__ = "CleanUpUseCase"


@pytest.fixture()
async def world(make_world: MakeWorld) -> AsyncIterator[World]:
    """One that knows what the use cases of this file take and give."""
    realms = ModuleExplorerRealmCodecRegistry.build_from_module_root(
        octopon.core, framework_run, sys.modules[__name__]
    )
    async with make_world(realms=realms) as the_world:
        yield the_world


@pytest.mark.parametrize(
    ("kind", "who"),
    [
        (_GuestMutationUseCase, "guest"),
        (_LoggedInMutationUseCase, "user:{}"),
        (_TransactionalMutationUseCase, "user:{}"),
    ],
)
async def test_a_mutation_is_recorded_for_who_made_it(
    world: World, kind: Any, who: str
) -> None:
    """With the app that it was made in."""
    who = who.format(world.user_ref_id)
    assert await world.execute(kind, _WhoArgs()) == _WhoResult(who)
    record = await _record_of(world, kind, who)
    assert record.source == make_component_properties().as_event_source()


@pytest.mark.parametrize(
    ("kind", "who"),
    [
        (_GuestReadonlyUseCase, "guest"),
        (_LoggedInReadonlyUseCase, "user:{}"),
        (_TransactionalReadonlyUseCase, "user:{}"),
        (_LoggedInStreamingUseCase, "user:{}"),
    ],
)
async def test_something_is_read_for_who_asks(
    world: World, kind: Any, who: str
) -> None:
    """Somebody who is logged in, or anybody."""
    who = who.format(world.user_ref_id)
    assert await world.execute(kind, _WhoArgs()) == _WhoResult(who)


async def test_a_guest_can_be_logged_in(world: World) -> None:
    """Then what they do can know who they are."""
    result = await world.execute(_GuestTokenUseCase, _WhoArgs())
    assert result == _WhoResult(str(world.user_ref_id))


@pytest.mark.parametrize("kind", [_LoggedInMutationUseCase, _LoggedInReadonlyUseCase])
async def test_a_user_verifies_their_address_before_anything_else(
    make_world: MakeWorld, kind: Any
) -> None:
    """Where the instance asks for that."""
    realms = ModuleExplorerRealmCodecRegistry.build_from_module_root(
        octopon.core, sys.modules[__name__]
    )
    verifying = make_global_properties(
        email_verification_strategy=OctoponEmailVerificationStrategy.VERIFY
    )
    async with make_world(realms=realms, global_properties=verifying) as world:
        bob = await world.sign_up(EmailAddress("bob@example.com"), verify=False)
        with pytest.raises(UserEmailNotVerifiedError):
            await world.execute(kind, _WhoArgs(), as_user=bob)
        carol = await world.sign_up(EmailAddress("carol@example.com"))
        assert await world.execute(kind, _WhoArgs(), as_user=carol) == _WhoResult(
            f"user:{carol}"
        )


@pytest.mark.parametrize("kind", [_LoggedInMutationUseCase, _LoggedInReadonlyUseCase])
async def test_a_user_who_is_not_there_can_do_nothing(world: World, kind: Any) -> None:
    """Whatever the token that they still have says."""
    with pytest.raises(UserNotFoundError):
        await world.execute(kind, _WhoArgs(), as_user=EntityId("77"))


_FOR_MEMBERS = [
    _OrganisationMutationUseCase,
    _TransactionalOrganisationMutationUseCase,
    _OrganisationReadonlyUseCase,
    _TransactionalOrganisationReadonlyUseCase,
    _OrganisationStreamingUseCase,
]
_FOR_OWNERS = [_OwnerMutationUseCase, _OwnerReadonlyUseCase]


@pytest.mark.parametrize("kind", [*_FOR_MEMBERS, *_FOR_OWNERS])
async def test_something_is_done_in_the_organisation_that_it_is_about(
    world: World, kind: Any
) -> None:
    """Which each request says, so that somebody can work in two of them at once."""
    use_case = world.use_case(kind)
    for name in ("Analytical Engines", "Looms"):
        organisation = await world.create_organisation(name)
        result = await world.execute(kind, _WhereArgs(organisation))
        assert result == _WhoResult(
            f"user:{world.user_ref_id}+organisation:{organisation}"
        )
    # The use case is there for all requests, so it knows of none of them.
    assert not hasattr(use_case, "_organisation_ref_id")


async def test_something_is_followed(world: World) -> None:
    """By somebody, and in the organisation that it is about."""
    who = f"user:{world.user_ref_id}"
    results = [it async for it in world.stream(_LoggedInStreamingUseCase, _WhoArgs())]
    assert results == [_WhoResult(who), _WhoResult("more")]

    organisation = await world.create_organisation()
    args = _WhereArgs(organisation)
    results = [it async for it in world.stream(_OrganisationStreamingUseCase, args)]
    assert results == [
        _WhoResult(f"{who}+organisation:{organisation}"),
        _WhoResult("more"),
    ]
    with pytest.raises(OrganisationNotFoundError):
        await anext(
            world.stream(
                _OrganisationStreamingUseCase,
                args,
                as_user=(await world.grace()).ref_id,
            )
        )


async def test_an_agent_works_in_an_organisation(world: World) -> None:
    """Its run knows who it is for, and so does what it gets."""
    organisation = await world.create_organisation()
    args = _WhereArgs(organisation)
    result = await world.execute(_OrganisationAgentUseCase, args)

    async with world.uow() as uow:
        run = await uow.get_for(Run).load_by_id(result.run_ref_id)
    who = f"user:{world.user_ref_id}+organisation:{organisation}"
    assert run.context_str == who
    assert run.brief is not None
    assert f"{run.ref_id} for {who}" in str(run.brief)
    assert _OrganisationAgentUseCase.brief_type() is _Brief
    with pytest.raises(OrganisationNotFoundError):
        await world.execute(
            _OrganisationAgentUseCase, args, as_user=(await world.grace()).ref_id
        )


async def test_a_mutation_is_recorded_for_the_organisation(world: World) -> None:
    """And for who made it."""
    organisation = await world.create_organisation()
    kind = _OrganisationMutationUseCase
    await world.execute(kind, _WhereArgs(organisation))
    who = f"user:{world.user_ref_id}+organisation:{organisation}"
    record = await _record_of(world, kind, who)
    assert record.args == {"organisation_ref_id": organisation.as_int()}


@pytest.mark.parametrize("kind", [*_FOR_MEMBERS, *_FOR_OWNERS])
async def test_an_organisation_does_not_exist_for_who_is_not_in_it(
    world: World, kind: Any
) -> None:
    """Whatever they are elsewhere."""
    bob = await world.sign_up(EmailAddress("bob@example.com"))
    await world.create_organisation(owner=bob)
    organisation = await world.create_organisation()
    with pytest.raises(OrganisationNotFoundError):
        await world.execute(kind, _WhereArgs(organisation), as_user=bob)
    with pytest.raises(OrganisationNotFoundError):
        await world.execute(kind, _WhereArgs(EntityId("77")))


async def test_a_role_and_a_membership_count_from_the_next_request(
    world: World,
) -> None:
    """Whether somebody gets them or loses them."""
    bob = await world.sign_up(EmailAddress("bob@example.com"))
    organisation = await world.create_organisation()
    args = _WhereArgs(organisation)

    async def can(kind: Any) -> bool:
        try:
            await world.execute(kind, args, as_user=bob)
        except (OrganisationNotFoundError, UnavailableForContextError):
            return False
        return True

    async def lose_membership() -> None:
        async with world.uow() as uow:
            repository = uow.get_for(Membership)
            [membership] = await repository.find_all_generic(user_ref_id=[bob])
            await repository.remove(world.domain_context(), membership.ref_id)

    await world.add_member(organisation, bob, OrganisationRole.MEMBER)
    assert [await can(kind) for kind in _FOR_MEMBERS] == [True] * 5
    assert [await can(kind) for kind in _FOR_OWNERS] == [False] * 2
    await lose_membership()
    await world.add_member(organisation, bob, OrganisationRole.OWNER)
    assert [await can(kind) for kind in _FOR_OWNERS] == [True] * 2
    await lose_membership()
    assert [await can(kind) for kind in _FOR_MEMBERS] == [False] * 5


async def test_a_background_job_is_recorded_for_the_system(world: World) -> None:
    """Under the name of the job. It runs every hour, unless it says otherwise."""
    assert await world.execute(_CleanUpUseCase, _WhoArgs()) == _WhoResult("system")
    record = await _record_of(world, _CleanUpUseCase, "system")
    assert record.source == "CleanUp@1.2.3"
    assert record.timestamp == DEFAULT_TEST_TIME
    use_case = world.use_case(_CleanUpUseCase)
    assert use_case.get_background_mutation_crontab() == "0 * * * *"


def test_a_background_job_needs_nothing_of_a_user() -> None:
    """There is none, so all that it asks for is there."""
    context = OctoponBackgroundMutationContext(Mock())
    assert context.allows([Env.LOCAL]) is None


async def _record_of(world: World, kind: Any, who: str) -> MutationInvocationRecord:
    """What the log has for a use case that somebody ran once."""
    recorder = world.invocation_recorder
    records, _ = await recorder.find_all_invocation_records_by_context_str(who, 0, 10)
    [record] = [record for record in records if record.name == kind.__name__]
    return record


async def test_the_logs_know_who_is_logged_in(world: World) -> None:
    """By their id alone. A role in an organisation cannot be asked of them."""
    user = await world.user()
    for context in (
        OctoponLoggedInMutationContext(Mock(), Mock(), user),
        OctoponLoggedInReadonlyContext(Mock(), user),
    ):
        assert context.log_identity() == LogIdentity(user_id=str(user.ref_id))
        assert context.allows(None) is None
        with pytest.raises(Exception, match="Invalid filter type"):
            context.allows([OrganisationRole.MEMBER])


async def test_the_logs_know_which_organisation_something_is_done_in(
    world: World,
) -> None:
    """By its id alone. Only roles can be asked of its member."""
    user = await world.user()
    ref_id = await world.create_organisation()
    async with world.uow() as uow:
        organisation = await uow.get_for(Organisation).load_by_id(ref_id)
        [membership] = await uow.get_for(Membership).find_all(ref_id)
    for context in (
        OctoponOrganisationMutationContext(
            Mock(), Mock(), user, organisation, membership
        ),
        OctoponOrganisationReadonlyContext(Mock(), user, organisation, membership),
    ):
        assert context.log_identity() == LogIdentity(
            user_id=str(user.ref_id), tags={"organisation_id": str(ref_id)}
        )
        assert context.allows(None) is None
        with pytest.raises(Exception, match="Invalid filter type"):
            context.allows([Env.LOCAL])
