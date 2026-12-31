"""Tests for how ThoughtForge configures the framework."""

import os
import sys
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import octopon.core
import pytest
from jupiter.framework.auth.auth_token import AuthToken
from jupiter.framework.auth.auth_token_stamper import AuthTokenStamper
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.mutation_inovcation.invocation_record import (
    MutationInvocationRecord,
)
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.telemetry.log_context import LogIdentity
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from jupiter.framework.time_provider import TimeProvider
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from jupiter.framework.value import EnumValue
from octopon.core import config
from octopon.core.app import (
    AppComponent,
    AppCore,
    AppDistribution,
    AppPlatform,
    AppShell,
    AppVersion,
)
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
    OctoponTransactionalLoggedInMutationUseCase,
    OctoponTransactionalLoggedInReadOnlyUseCase,
    build_global_properties,
    load_config_project_env,
)
from octopon.core.env import Env
from octopon.core.instance import Instance
from octopon.core.testing.config import (
    make_component_properties,
    make_global_properties,
)
from octopon.core.testing.world import MakeWorld, World
from octopon.core.universe import Universe

_STAMPER = AuthTokenStamper("a secret that is long enough for a test", TimeProvider())
_USER = EntityId("7")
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
        *("OWN", "KEY"),
    ):
        os.environ.pop(name, None)
    (tmp_path / "Config.global").write_text(
        'PUBLIC_NAME=ThoughtForge\nDESCRIPTION="A tool"\nUNIVERSE=dev\n'
        "ENV=local\nINSTANCE=TO-FILL\nVERSION=1.2.3\n"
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
    )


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
        octopon.core, sys.modules[__name__]
    )
    async with make_world(realms=realms) as the_world:
        yield the_world


@pytest.mark.parametrize(
    ("kind", "as_user", "who"),
    [
        (_GuestMutationUseCase, None, "guest"),
        (_LoggedInMutationUseCase, _USER, "user:7"),
        (_TransactionalMutationUseCase, _USER, "user:7"),
    ],
)
async def test_a_mutation_is_recorded_for_who_made_it(
    world: World, kind: Any, as_user: EntityId | None, who: str
) -> None:
    """With the app that it was made in."""
    assert await world.execute(kind, _WhoArgs(), as_user=as_user) == _WhoResult(who)
    record = await _only_record(world, who)
    assert record.name == kind.__name__
    assert record.source == make_component_properties().as_event_source()


@pytest.mark.parametrize(
    ("kind", "as_user", "who"),
    [
        (_GuestReadonlyUseCase, None, "guest"),
        (_LoggedInReadonlyUseCase, _USER, "user:7"),
        (_TransactionalReadonlyUseCase, _USER, "user:7"),
    ],
)
async def test_something_is_read_for_who_asks(
    world: World, kind: Any, as_user: EntityId | None, who: str
) -> None:
    """Somebody who is logged in, or anybody."""
    assert await world.execute(kind, _WhoArgs(), as_user=as_user) == _WhoResult(who)


async def test_a_guest_can_be_logged_in(world: World) -> None:
    """Then what they do can know who they are."""
    result = await world.execute(_GuestTokenUseCase, _WhoArgs(), as_user=_USER)
    assert result == _WhoResult("7")


async def test_a_background_job_is_recorded_for_the_system(world: World) -> None:
    """Under the name of the job. It runs every hour, unless it says otherwise."""
    assert await world.execute(_CleanUpUseCase, _WhoArgs()) == _WhoResult("system")
    record = await _only_record(world, "system")
    assert record.source == "CleanUp@1.2.3"
    assert record.timestamp == DEFAULT_TEST_TIME
    use_case = world.use_case(_CleanUpUseCase)
    assert use_case.get_background_mutation_crontab() == "0 * * * *"


def test_a_background_job_needs_nothing_of_a_user() -> None:
    """There is none, so all that it asks for is there."""
    context = OctoponBackgroundMutationContext(Mock())
    assert context.allows([Env.LOCAL]) is None


async def _only_record(world: World, who: str) -> MutationInvocationRecord:
    """What the log has for somebody, who did one thing."""
    recorder = world.invocation_recorder
    records, _ = await recorder.find_all_invocation_records_by_context_str(who, 0, 10)
    [record] = records
    return record


def _token() -> AuthToken:
    return _STAMPER.stamp_for_general_long(_USER)


@pytest.mark.parametrize(
    "context",
    [
        OctoponLoggedInMutationContext(Mock(), _token()),
        OctoponLoggedInReadonlyContext(_token()),
    ],
    ids=["mutation", "readonly"],
)
def test_the_logs_know_who_is_logged_in(
    context: OctoponLoggedInMutationContext | OctoponLoggedInReadonlyContext,
) -> None:
    """By their id alone. Nothing else can be asked of them yet."""
    assert context.log_identity() == LogIdentity(user_id="7")
    assert context.allows(None) is None
    with pytest.raises(Exception, match="Invalid filter type"):
        context.allows([Env.LOCAL])
