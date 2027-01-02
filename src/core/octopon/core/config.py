"""Configuration for the ThoughtForge app."""

import abc
import copy
import os
from collections.abc import AsyncGenerator, Callable
from contextlib import aclosing
from dataclasses import dataclass
from pathlib import Path
from typing import Generic, Self, TypeVar, cast

import dotenv
from jupiter.framework.auth.auth_token import AuthToken
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.trace_id import TraceId
from jupiter.framework.component_properties import ComponentProperties
from jupiter.framework.context import DomainContext
from jupiter.framework.entity import CrownEntity
from jupiter.framework.errors import InputValidationError
from jupiter.framework.global_properties import GlobalProperties
from jupiter.framework.run.agent_use_case import AgentUseCase, RunStartedResult
from jupiter.framework.run.ports import RunPorts
from jupiter.framework.storage.repository import (
    DomainStorageEngine,
    DomainUnitOfWork,
    EntityNotFoundError,
)
from jupiter.framework.telemetry.log_context import LogIdentity
from jupiter.framework.use_case import (
    BackgroundMutationContext,
    BackgroundMutationUseCase,
    EmptySession,
    GuestMutationContext,
    GuestMutationUseCase,
    GuestReadonlyContext,
    GuestReadonlyUseCase,
    GuestSession,
    LoggedInMutationContext,
    LoggedInMutationUseCase,
    LoggedInReadonlyContext,
    LoggedInReadonlyUseCase,
    LoggedInSession,
    LoggedInStreamingUseCase,
    TransactionalLoggedInMutationUseCase,
    TransactionalLoggedInReadOnlyUseCase,
    background_mutation_use_case,
)
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
)
from jupiter.framework.utils.find_up_the_dir_tree import find_up_the_dir_tree
from jupiter.framework.value import CompositeValue, EnumValue
from octopon.core.app import (
    AppComponent,
    AppCore,
    AppDistribution,
    AppPlatform,
    AppShell,
    AppVersion,
)
from octopon.core.apps.sub.source.app_source import AppSource
from octopon.core.apps.sub.template.templates import AppTemplates
from octopon.core.backend_blend import (
    OctoponAgentBackend,
    OctoponAuthProvider,
    OctoponEmailVerificationStrategy,
    OctoponNotificationsBackend,
)
from octopon.core.env import Env
from octopon.core.health.database_check import DatabaseCheck
from octopon.core.instance import Instance
from octopon.core.notifications.notification_sender import NotificationSender
from octopon.core.universe import Universe
from octopon.core.users.root import User, UserEmailNotVerifiedError
from octopon.core.users.sub.auth_apple.oauth_client import AppleOauthClient
from octopon.core.users.sub.auth_google.oauth_client import GoogleOauthClient
from octopon.core.users.sub.email_verification.email_sender import EmailSender
from octopon.core.users.sub.organisation.root import (
    Organisation,
    OrganisationNotFoundError,
)
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.root import Membership

_UseCaseArgsT = TypeVar("_UseCaseArgsT", bound=UseCaseArgsBase)
_UseCaseResultT = TypeVar("_UseCaseResultT", bound=UseCaseResultBase | None)
_BriefT = TypeVar("_BriefT", bound=CompositeValue)
_ResultT = TypeVar("_ResultT", bound=CompositeValue)


# Only with names, as those of the framework are not there in every program either.
@dataclass(frozen=True, kw_only=True)
class OctoponPorts(RunPorts):
    """The ports for the ThoughtForge app."""

    domain_storage_engine: DomainStorageEngine
    database_check: DatabaseCheck
    email_sender: EmailSender
    notification_sender: NotificationSender
    # Not there in a program that has nothing to do with the source of apps.
    app_source: AppSource | None = None
    # Not there in a program that makes no apps.
    app_templates: AppTemplates | None = None
    # Not there in a program where nobody signs in.
    google_oauth_client: GoogleOauthClient | None = None
    apple_oauth_client: AppleOauthClient | None = None

    def need_app_source(self) -> AppSource:
        """What keeps the source of apps."""
        if self.app_source is None:
            raise Exception("This program does not get to the source of apps")
        return self.app_source

    def need_app_templates(self) -> AppTemplates:
        """What apps are made from."""
        if self.app_templates is None:
            raise Exception("This program does not make apps")
        return self.app_templates

    def google_oauth_client_if_on(
        self, global_properties: "OctoponGlobalProperties"
    ) -> GoogleOauthClient:
        """What asks Google who somebody is, unless this instance does not have that."""
        if global_properties.auth_provider != OctoponAuthProvider.LOCAL_GOOGLE_APPLE:
            raise InputValidationError("Nobody signs in with Google here")
        if self.google_oauth_client is None:
            raise Exception("This program does not talk to Google")
        return self.google_oauth_client

    def apple_oauth_client_if_on(
        self, global_properties: "OctoponGlobalProperties"
    ) -> AppleOauthClient:
        """What asks Apple who somebody is, unless this instance does not have that."""
        if global_properties.auth_provider != OctoponAuthProvider.LOCAL_GOOGLE_APPLE:
            raise InputValidationError("Nobody signs in with Apple here")
        if self.apple_oauth_client is None:
            raise Exception("This program does not talk to Apple")
        return self.apple_oauth_client


@dataclass(frozen=True)
class OctoponGlobalProperties(GlobalProperties):
    """UseCase-level properties."""

    public_name: str
    description: str
    universe: Universe
    env: Env
    instance: Instance
    version: AppVersion
    auth_provider: OctoponAuthProvider
    email_verification_strategy: OctoponEmailVerificationStrategy
    notifications_backend: OctoponNotificationsBackend
    agent_backend: OctoponAgentBackend
    quick_edit_cost_limit_usd: float

    def allows(
        self, only_for: list[EnumValue] | None, excluded: list[EnumValue] | None
    ) -> bool:
        """Whether a use case with these filters is there in this deployment."""
        return _passes_filters(self._value_of_kind, only_for, excluded)

    def _value_of_kind(self, filter_val: EnumValue) -> EnumValue:
        """What this deployment has of the kind of thing a filter names."""
        if isinstance(filter_val, Env):
            return self.env
        if isinstance(filter_val, OctoponNotificationsBackend):
            return self.notifications_backend
        if isinstance(filter_val, OctoponAgentBackend):
            return self.agent_backend
        raise Exception(f"Invalid filter type: {type(filter_val)}")


def _passes_filters(
    value_of_kind: Callable[[EnumValue], EnumValue | None],
    only_for: list[EnumValue] | None,
    excluded: list[EnumValue] | None,
) -> bool:
    """Whether what `value_of_kind` says of each kind passes the filters.

    For each kind of thing `only_for` names (an environment, a shell), the value
    must be one of those it lists, and it must be none of those `excluded` lists.
    """
    for filter_val in only_for or []:
        same_kind = [
            other for other in only_for or [] if type(other) is type(filter_val)
        ]
        if value_of_kind(filter_val) not in same_kind:
            return False
    return all(value_of_kind(filter_val) != filter_val for filter_val in excluded or [])


def load_config_project_env(config_project_path: Path) -> None:
    """Load Config.project and optional Config.project.secret from the same directory."""
    dotenv.load_dotenv(dotenv_path=config_project_path, verbose=True)
    config_project_secrets_path = config_project_path.with_name("Config.project.secret")
    if config_project_secrets_path.exists():
        dotenv.load_dotenv(
            dotenv_path=config_project_secrets_path, verbose=True, override=True
        )


def build_global_properties() -> OctoponGlobalProperties:
    """Build the global properties from the environment."""
    global_config_path = find_up_the_dir_tree(Path(__file__).parent, "Config.global")

    dotenv.load_dotenv(dotenv_path=global_config_path, verbose=True)

    public_name = cast(str, os.getenv("PUBLIC_NAME"))
    description = cast(str, os.getenv("DESCRIPTION"))
    universe = Universe(cast(str, os.getenv("UNIVERSE")))
    env = Env(cast(str, os.getenv("ENV")))
    instance = Instance(cast(str, os.getenv("INSTANCE")))
    version = AppVersion(cast(str, os.getenv("VERSION")))
    auth_provider = OctoponAuthProvider(cast(str, os.getenv("AUTH_PROVIDER")))
    email_verification_strategy = OctoponEmailVerificationStrategy(
        cast(str, os.getenv("EMAIL_VERIFICATION_STRATEGY"))
    )
    notifications_backend = OctoponNotificationsBackend(
        cast(str, os.getenv("NOTIFICATIONS"))
    )
    agent_backend = OctoponAgentBackend(cast(str, os.getenv("AGENT")))
    quick_edit_cost_limit_usd = float(cast(str, os.getenv("QUICK_EDIT_COST_LIMIT_USD")))

    return OctoponGlobalProperties(
        public_name=public_name,
        description=description,
        universe=universe,
        env=env,
        instance=instance,
        version=version,
        auth_provider=auth_provider,
        email_verification_strategy=email_verification_strategy,
        notifications_backend=notifications_backend,
        agent_backend=agent_backend,
        quick_edit_cost_limit_usd=quick_edit_cost_limit_usd,
    )


@dataclass(frozen=True)
class OctoponComponentProperties(ComponentProperties):
    """The particulars of the ThoughtForge app."""

    _component: AppComponent
    _core: AppCore | None
    _the_shell: AppShell | None
    _platform: AppPlatform | None
    _distribution: AppDistribution | None
    _version: AppVersion

    @staticmethod
    def for_app(
        core: AppCore,
        the_shell: AppShell,
        platform: AppPlatform,
        distribution: AppDistribution,
        version: AppVersion,
    ) -> "OctoponComponentProperties":
        """Create the particulars of an app that somebody uses."""
        return OctoponComponentProperties(
            _component=AppComponent.app(),
            _core=core,
            _the_shell=the_shell,
            _platform=platform,
            _distribution=distribution,
            _version=version,
        )

    @staticmethod
    def for_cron(
        component: AppComponent, version: AppVersion
    ) -> "OctoponComponentProperties":
        """Create the particulars of a job in the background."""
        if component.is_app():
            raise Exception("App component cannot be used for cron.")
        return OctoponComponentProperties(
            _component=component,
            _core=None,
            _the_shell=None,
            _platform=None,
            _distribution=None,
            _version=version,
        )

    def allows(
        self, only_for: list[EnumValue] | None, excluded: list[EnumValue] | None
    ) -> bool:
        """Whether a use case with these filters is there for this app or cron."""
        return _passes_filters(self._value_of_kind, only_for, excluded)

    def _value_of_kind(self, filter_val: EnumValue) -> EnumValue | None:
        """What this app has of the kind of thing a filter names; a cron has no core."""
        if isinstance(filter_val, AppCore):
            return self._core
        elif isinstance(filter_val, AppShell):
            return self._the_shell
        elif isinstance(filter_val, AppPlatform):
            return self._platform
        elif isinstance(filter_val, AppDistribution):
            return self._distribution
        raise Exception(f"Invalid filter type: {type(filter_val)}")

    def as_event_source(self) -> str:
        """The event source of the app."""
        if self._component.is_app():
            return f"{self._component}:{self._core}:{self._the_shell}:{self._platform}:{self._distribution}@{self._version}"
        else:
            return f"{self._component}@{self._version}"


@dataclass(frozen=True)
class OctoponGuestSession(GuestSession):
    """A ThoughtForge specific guest use case session."""


@dataclass(frozen=True)
class OctoponLoggedInSession(LoggedInSession):
    """A ThoughtForge specific logged in use case session."""


@use_case_args
class OctoponOrganisationArgs(UseCaseArgsBase):
    """The args of a use case about an organisation, which says which one in each request."""

    organisation_ref_id: EntityId


_OrganisationArgsT = TypeVar("_OrganisationArgsT", bound=OctoponOrganisationArgs)
_InOrganisationT = TypeVar("_InOrganisationT", bound=CrownEntity)


def _first_unmet(
    only_for: list[EnumValue | list[EnumValue]] | None,
    organisation_role: OrganisationRole | None = None,
) -> EnumValue | None:
    """The first thing a use case needs of who is logged in that is not there.

    A list in `only_for` is a group of them, all of which are needed too. There is
    a role in an organisation only for what is about one. So a use case that asks for
    it, and is not, is an error, and not one that all may use.
    """
    for filter_val in only_for or []:
        for needed in filter_val if isinstance(filter_val, list) else [filter_val]:
            if not isinstance(needed, OrganisationRole) or organisation_role is None:
                raise Exception(f"Invalid filter type: {type(needed)}")
            if not organisation_role.is_enough_for(needed):
                return needed
    return None


async def _load_logged_in_user(ports: OctoponPorts, auth_token: AuthToken) -> User:
    """The user that a logged in use case runs for.

    Until they verify their email address, where that is asked of them, there is
    nothing that they can do.
    """
    async with ports.domain_storage_engine.get_unit_of_work() as uow:
        user = await uow.get_for(User).load_by_id(auth_token.user_ref_id)
    if not user.verified:
        raise UserEmailNotVerifiedError("Verify the email address first")
    return user


async def _load_organisation(
    ports: OctoponPorts, user: User, organisation_ref_id: EntityId
) -> tuple[Organisation, Membership]:
    """The organisation that a use case is about, and the membership of who it runs for.

    To whoever is not in it, it does not exist.
    """
    async with ports.domain_storage_engine.get_unit_of_work() as uow:
        memberships = await uow.get_for(Membership).find_all_generic(
            parent_ref_id=organisation_ref_id, user_ref_id=[user.ref_id]
        )
        if not memberships:
            raise OrganisationNotFoundError(
                f"Organisation with id {organisation_ref_id} does not exist"
            )
        organisation = await uow.get_for(Organisation).load_by_id(organisation_ref_id)
    return organisation, memberships[0]


@dataclass(frozen=True)
class OctoponGuestMutationContext(GuestMutationContext):
    """A ThoughtForge specific guest mutation use case context."""

    def as_str(self) -> str:
        """The string representation of the context."""
        return "guest"


@dataclass(frozen=True)
class OctoponGuestReadonlyContext(GuestReadonlyContext):
    """A ThoughtForge specific guest readonly use case context."""

    def as_str(self) -> str:
        """The string representation of the context."""
        return "guest"


@dataclass(frozen=True)
class OctoponLoggedInMutationContext(LoggedInMutationContext):
    """A ThoughtForge specific logged in mutation use case context."""

    user: User

    def as_str(self) -> str:
        """The string representation of the context."""
        return f"user:{self.user.ref_id}"

    def log_identity(self) -> LogIdentity | None:
        """The user this runs for, by their id alone."""
        return LogIdentity(user_id=str(self.user.ref_id))

    def allows(
        self, only_for: list[EnumValue | list[EnumValue]] | None
    ) -> EnumValue | None:
        """The first of what the use case needs that the user lacks."""
        return _first_unmet(only_for)


@dataclass(frozen=True)
class OctoponBackgroundMutationContext(BackgroundMutationContext):
    """A ThoughtForge specific background mutation use case context."""

    def as_str(self) -> str:
        """The string representation of the context."""
        return "system"

    def allows(
        self, only_for: list[EnumValue | list[EnumValue]] | None
    ) -> EnumValue | None:
        """Does the particular context allow an use case invocation."""
        return None


@dataclass(frozen=True)
class OctoponLoggedInReadonlyContext(LoggedInReadonlyContext):
    """A ThoughtForge specific logged in readonly use case context."""

    user: User

    def as_str(self) -> str:
        """The string representation of the context."""
        return f"user:{self.user.ref_id}"

    def log_identity(self) -> LogIdentity | None:
        """The user this runs for, by their id alone."""
        return LogIdentity(user_id=str(self.user.ref_id))

    def allows(
        self, only_for: list[EnumValue | list[EnumValue]] | None
    ) -> EnumValue | None:
        """The first of what the use case needs that the user lacks."""
        return _first_unmet(only_for)


@dataclass(frozen=True)
class OctoponOrganisationMutationContext(OctoponLoggedInMutationContext):
    """The context of a mutation use case about an organisation, for one of its members."""

    organisation: Organisation
    membership: Membership

    def as_str(self) -> str:
        """The string representation of the context."""
        return f"{super().as_str()}+organisation:{self.organisation.ref_id}"

    def log_identity(self) -> LogIdentity | None:
        """The user this runs for and the organisation it is about, by their ids alone."""
        return LogIdentity(
            user_id=str(self.user.ref_id),
            tags={"organisation_id": str(self.organisation.ref_id)},
        )

    def allows(
        self, only_for: list[EnumValue | list[EnumValue]] | None
    ) -> EnumValue | None:
        """The first of what the use case needs that the member lacks."""
        return _first_unmet(only_for, self.membership.role)


@dataclass(frozen=True)
class OctoponOrganisationReadonlyContext(OctoponLoggedInReadonlyContext):
    """The context of a readonly use case about an organisation, for one of its members."""

    organisation: Organisation
    membership: Membership

    def as_str(self) -> str:
        """The string representation of the context."""
        return f"{super().as_str()}+organisation:{self.organisation.ref_id}"

    def log_identity(self) -> LogIdentity | None:
        """The user this runs for and the organisation it is about, by their ids alone."""
        return LogIdentity(
            user_id=str(self.user.ref_id),
            tags={"organisation_id": str(self.organisation.ref_id)},
        )

    def allows(
        self, only_for: list[EnumValue | list[EnumValue]] | None
    ) -> EnumValue | None:
        """The first of what the use case needs that the member lacks."""
        return _first_unmet(only_for, self.membership.role)


class OctoponGuestMutationUseCase(
    GuestMutationUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponComponentProperties,
        OctoponGuestSession,
        OctoponGuestMutationContext,
        _UseCaseArgsT,
        _UseCaseResultT,
    ],
    abc.ABC,
    Generic[_UseCaseArgsT, _UseCaseResultT],
):
    """A command that does some sort of mutation, but does not assume a logged in user."""

    async def _construct_context(
        self, auth_token: AuthToken | None, domain_context: DomainContext
    ) -> OctoponGuestMutationContext:
        return OctoponGuestMutationContext(
            auth_token=auth_token, domain_context=domain_context
        )


class OctoponGuestReadonlyUseCase(
    GuestReadonlyUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponComponentProperties,
        OctoponGuestSession,
        OctoponGuestReadonlyContext,
        _UseCaseArgsT,
        _UseCaseResultT,
    ],
    abc.ABC,
    Generic[_UseCaseArgsT, _UseCaseResultT],
):
    """A command that does not mutate anything, and does not assume a logged in user."""

    async def _construct_context(
        self, auth_token: AuthToken | None
    ) -> OctoponGuestReadonlyContext:
        return OctoponGuestReadonlyContext(auth_token)


class OctoponLoggedInMutationUseCase(
    LoggedInMutationUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponComponentProperties,
        OctoponLoggedInSession,
        OctoponLoggedInMutationContext,
        _UseCaseArgsT,
        _UseCaseResultT,
    ],
    abc.ABC,
    Generic[_UseCaseArgsT, _UseCaseResultT],
):
    """A command that does some sort of mutation, and assumes a logged-in user."""

    async def _construct_context(
        self, auth_token: AuthToken, domain_context: DomainContext
    ) -> OctoponLoggedInMutationContext:
        """Build a context here."""
        user = await _load_logged_in_user(self._ports, auth_token)

        return OctoponLoggedInMutationContext(
            auth_token=auth_token, domain_context=domain_context, user=user
        )


class OctoponTransactionalLoggedInMutationUseCase(
    OctoponLoggedInMutationUseCase[_UseCaseArgsT, _UseCaseResultT],
    TransactionalLoggedInMutationUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponComponentProperties,
        OctoponLoggedInSession,
        OctoponLoggedInMutationContext,
        _UseCaseArgsT,
        _UseCaseResultT,
    ],
    abc.ABC,
    Generic[_UseCaseArgsT, _UseCaseResultT],
):
    """A command that does some sort of mutation transactionally, and assumes a logged-in user."""


class OctoponLoggedInReadonlyUseCase(
    LoggedInReadonlyUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponComponentProperties,
        OctoponLoggedInSession,
        OctoponLoggedInReadonlyContext,
        _UseCaseArgsT,
        _UseCaseResultT,
    ],
    abc.ABC,
    Generic[_UseCaseArgsT, _UseCaseResultT],
):
    """A command that does some sort of read in the app, and assumes a logged-in user."""

    async def _construct_context(
        self, auth_token: AuthToken
    ) -> OctoponLoggedInReadonlyContext:
        """Build a context here."""
        user = await _load_logged_in_user(self._ports, auth_token)

        return OctoponLoggedInReadonlyContext(auth_token=auth_token, user=user)


class OctoponTransactionalLoggedInReadOnlyUseCase(
    OctoponLoggedInReadonlyUseCase[_UseCaseArgsT, _UseCaseResultT],
    TransactionalLoggedInReadOnlyUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponComponentProperties,
        OctoponLoggedInSession,
        OctoponLoggedInReadonlyContext,
        _UseCaseArgsT,
        _UseCaseResultT,
    ],
    abc.ABC,
    Generic[_UseCaseArgsT, _UseCaseResultT],
):
    """A command that does some sort of read in the app transactionally, and assumes a logged-in user."""


class OctoponLoggedInStreamingUseCase(
    OctoponLoggedInReadonlyUseCase[_UseCaseArgsT, _UseCaseResultT],
    LoggedInStreamingUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponComponentProperties,
        OctoponLoggedInSession,
        OctoponLoggedInReadonlyContext,
        _UseCaseArgsT,
        _UseCaseResultT,
    ],
    abc.ABC,
    Generic[_UseCaseArgsT, _UseCaseResultT],
):
    """A command that follows something in the app, and assumes a logged-in user."""


class _AboutAnOrganisation:
    """What the use cases about an organisation have in common."""

    _organisation_ref_id: EntityId

    def _about(self, args: OctoponOrganisationArgs) -> Self:
        """The same use case, which knows what organisation this request is about.

        The framework builds a context without the args. The use case itself is
        there for all requests, so what one of them is about goes in a copy.
        """
        use_case = copy.copy(self)
        use_case._organisation_ref_id = args.organisation_ref_id
        return use_case

    async def _load_in_organisation(
        self,
        uow: DomainUnitOfWork,
        entity_type: type[_InOrganisationT],
        ref_id: EntityId,
    ) -> _InOrganisationT:
        """Something that belongs to the organisation, archived or not.

        What belongs to another one does not exist, as far as anybody here may
        know. So this is how to load what a request has the id of.
        """
        found = await uow.get_for(entity_type).find_all_generic(
            parent_ref_id=self._organisation_ref_id,
            allow_archived=True,
            ref_id=[ref_id],
        )
        if not found:
            raise EntityNotFoundError(
                f"{entity_type.__name__} with id {ref_id} does not exist"
            )
        return found[0]


class OctoponOrganisationMutationUseCase(
    _AboutAnOrganisation,
    LoggedInMutationUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponComponentProperties,
        OctoponLoggedInSession,
        OctoponOrganisationMutationContext,
        _OrganisationArgsT,
        _UseCaseResultT,
    ],
    abc.ABC,
    Generic[_OrganisationArgsT, _UseCaseResultT],
):
    """A command that does some sort of mutation in an organisation, for one of its members."""

    async def execute(
        self, session: OctoponLoggedInSession, args: _OrganisationArgsT
    ) -> tuple[OctoponOrganisationMutationContext, _UseCaseResultT]:
        """Execute the command's action."""
        return await super(
            OctoponOrganisationMutationUseCase, self._about(args)
        ).execute(session, args)

    async def _construct_context(
        self, auth_token: AuthToken, domain_context: DomainContext
    ) -> OctoponOrganisationMutationContext:
        """Build a context here."""
        user = await _load_logged_in_user(self._ports, auth_token)
        organisation, membership = await _load_organisation(
            self._ports, user, self._organisation_ref_id
        )

        return OctoponOrganisationMutationContext(
            auth_token=auth_token,
            domain_context=domain_context,
            user=user,
            organisation=organisation,
            membership=membership,
        )


class OctoponTransactionalOrganisationMutationUseCase(
    OctoponOrganisationMutationUseCase[_OrganisationArgsT, _UseCaseResultT],
    TransactionalLoggedInMutationUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponComponentProperties,
        OctoponLoggedInSession,
        OctoponOrganisationMutationContext,
        _OrganisationArgsT,
        _UseCaseResultT,
    ],
    abc.ABC,
    Generic[_OrganisationArgsT, _UseCaseResultT],
):
    """A command that does some sort of mutation in an organisation transactionally, for one of its members."""


class OctoponOrganisationAgentUseCase(
    OctoponOrganisationMutationUseCase[_OrganisationArgsT, RunStartedResult],
    AgentUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponComponentProperties,
        OctoponLoggedInSession,
        OctoponOrganisationMutationContext,
        _OrganisationArgsT,
        _BriefT,
        _ResultT,
    ],
    abc.ABC,
    Generic[_OrganisationArgsT, _BriefT, _ResultT],
):
    """A command that an agent works for in an organisation, for one of its members."""


class OctoponOrganisationReadonlyUseCase(
    _AboutAnOrganisation,
    LoggedInReadonlyUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponComponentProperties,
        OctoponLoggedInSession,
        OctoponOrganisationReadonlyContext,
        _OrganisationArgsT,
        _UseCaseResultT,
    ],
    abc.ABC,
    Generic[_OrganisationArgsT, _UseCaseResultT],
):
    """A command that does some sort of read in an organisation, for one of its members."""

    async def execute(
        self, session: OctoponLoggedInSession, args: _OrganisationArgsT
    ) -> tuple[OctoponOrganisationReadonlyContext, _UseCaseResultT]:
        """Execute the command's action."""
        return await super(
            OctoponOrganisationReadonlyUseCase, self._about(args)
        ).execute(session, args)

    async def _construct_context(
        self, auth_token: AuthToken
    ) -> OctoponOrganisationReadonlyContext:
        """Build a context here."""
        user = await _load_logged_in_user(self._ports, auth_token)
        organisation, membership = await _load_organisation(
            self._ports, user, self._organisation_ref_id
        )

        return OctoponOrganisationReadonlyContext(
            auth_token=auth_token,
            user=user,
            organisation=organisation,
            membership=membership,
        )


class OctoponTransactionalOrganisationReadOnlyUseCase(
    OctoponOrganisationReadonlyUseCase[_OrganisationArgsT, _UseCaseResultT],
    TransactionalLoggedInReadOnlyUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponComponentProperties,
        OctoponLoggedInSession,
        OctoponOrganisationReadonlyContext,
        _OrganisationArgsT,
        _UseCaseResultT,
    ],
    abc.ABC,
    Generic[_OrganisationArgsT, _UseCaseResultT],
):
    """A command that does some sort of read in an organisation transactionally, for one of its members."""


class OctoponOrganisationStreamingUseCase(
    OctoponOrganisationReadonlyUseCase[_OrganisationArgsT, _UseCaseResultT],
    LoggedInStreamingUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponComponentProperties,
        OctoponLoggedInSession,
        OctoponOrganisationReadonlyContext,
        _OrganisationArgsT,
        _UseCaseResultT,
    ],
    abc.ABC,
    Generic[_OrganisationArgsT, _UseCaseResultT],
):
    """A command that follows something in an organisation, for one of its members."""

    async def stream(
        self, session: OctoponLoggedInSession, args: _OrganisationArgsT
    ) -> AsyncGenerator[_UseCaseResultT, None]:
        """Execute the command's action, and give each result when it is there."""
        async with aclosing(
            super(OctoponOrganisationStreamingUseCase, self._about(args)).stream(
                session, args
            )
        ) as results:
            async for result in results:
                yield result


@background_mutation_use_case("0 * * * *")
class OctoponBackgroundMutationUseCase(
    BackgroundMutationUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponComponentProperties,
        OctoponBackgroundMutationContext,
        _UseCaseArgsT,
        _UseCaseResultT,
    ],
    abc.ABC,
    Generic[_UseCaseArgsT, _UseCaseResultT],
):
    """A command which does some sort of mutation for the app in the background."""

    async def _construct_context(
        self, domain_context: DomainContext
    ) -> OctoponBackgroundMutationContext:
        return OctoponBackgroundMutationContext(domain_context=domain_context)

    async def _build_domain_context(self, session: EmptySession) -> DomainContext:
        """Build the domain context shared by this background mutation."""
        _ = session
        return DomainContext.build_with_no_context_str(
            OctoponComponentProperties.for_cron(
                component=AppComponent.from_use_case_class_name(
                    self.__class__.__name__,
                ),
                version=self._global_properties.version,
            ),
            TraceId.new(),
            self._time_provider.get_current_time(),
        )
