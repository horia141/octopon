"""The world that the tests of the core run in: a real database, and a clock that stands still.

A test gets one from the `world` fixture, and runs a use case in it the way the server would:

    result = await world.execute(HealthCheckUseCase, HealthCheckArgs())

Nothing of ours is replaced. Only what is outside of ThoughtForge is, and time, which moves when a
test moves it (`world.time`). Each world has a database of its own. It is a copy of one with every
migration, which takes much less time than to migrate one.

Two people have signed up already. One is Grace, who is in no organisation (`world.grace()`).
The other is Ada, and a use case is run by her unless the test says who by with
`as_user`. That is somebody else who signed up (`world.sign_up`), or nobody (`AS_GUEST`).

No email leaves it. What would have been sent is in `world.email_sender`. It does not ask Google
or Apple either: `world.google` and `world.apple` say who somebody is there, once the instance has
them (`WITH_GOOGLE_APPLE`).
"""

import functools
import shutil
import tempfile
from collections.abc import AsyncGenerator, AsyncIterator, Callable
from contextlib import AbstractAsyncContextManager, aclosing, asynccontextmanager
from pathlib import Path
from typing import Any, Final, TypeVar, cast

import octopon.core
from jupiter.framework import run as framework_run
from jupiter.framework.auth.auth_token import AuthToken
from jupiter.framework.auth.auth_token_ext import AuthTokenExt
from jupiter.framework.auth.auth_token_stamper import AuthTokenStamper
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.trace_id import TraceId
from jupiter.framework.concepts.registry import ConceptRegistry
from jupiter.framework.concepts.standard import ModuleExplorerConceptRegistry
from jupiter.framework.context import DomainContext
from jupiter.framework.mutation_inovcation.recorder import MutationInvocationRecorder
from jupiter.framework.mutation_inovcation.recorders.impl.postgres import (
    PostgresMutationInvocationStorageEngine,
)
from jupiter.framework.mutation_inovcation.recorders.persistent import (
    PersistentMutationInvocationRecorder,
)
from jupiter.framework.object_store.impl.folder import FolderObjectStore
from jupiter.framework.progress_reporter.reporters.noop import (
    NoOpProgressReporterFactory,
)
from jupiter.framework.realm.realm import RealmCodecRegistry
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.run.bus.impl.in_memory import InMemoryRunBus
from jupiter.framework.storage.postgres.storage_engine import (
    PostgresDomainStorageEngine,
)
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.testing.fixed_time_provider import FixedTimeProvider
from jupiter.framework.testing.postgres_server import PostgresServer
from jupiter.framework.testing.uniquely_stamped_invocation_recorder import (
    UniquelyStampedMutationInvocationRecorder,
)
from jupiter.framework.time_provider import TimeProvider
from jupiter.framework.use_case import (
    BackgroundMutationUseCase,
    EmptySession,
    GuestMutationUseCase,
    GuestReadonlyUseCase,
    LoggedInMutationUseCase,
    LoggedInReadonlyUseCase,
    LoggedInStreamingUseCase,
    UseCase,
)
from jupiter.framework.use_case_io import UseCaseArgsBase, UseCaseResultBase
from jupiter.framework.utils.find_up_the_dir_tree import find_up_the_dir_tree
from octopon.core.apps.name import AppName
from octopon.core.apps.sub.source.impl.git import GitAppSource
from octopon.core.apps.sub.template.name import AppTemplateName
from octopon.core.apps.sub.template.templates import AppTemplates
from octopon.core.apps.use_case.archive import ArchiveAppArgs, ArchiveAppUseCase
from octopon.core.apps.use_case.create import CreateAppArgs, CreateAppUseCase
from octopon.core.backend_blend import (
    OctoponAuthProvider,
    OctoponNotificationsBackend,
)
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.system_url import SystemUrl
from octopon.core.common.timezone import Timezone
from octopon.core.config import (
    OctoponGlobalProperties,
    OctoponGuestSession,
    OctoponLoggedInSession,
    OctoponPorts,
)
from octopon.core.health.database_check import DatabaseCheck
from octopon.core.health.impl.postgres_database_check import PostgresDatabaseCheck
from octopon.core.testing.config import (
    make_component_properties,
    make_domain_context,
    make_global_properties,
    make_postgres_connection,
)
from octopon.core.testing.recording_email_sender import RecordingEmailSender
from octopon.core.testing.recording_notification_sender import (
    RecordingNotificationSender,
)
from octopon.core.users.name import UserName
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.root import User, UserRepository
from octopon.core.users.sub.auth_apple.user_info import AppleUserInfo
from octopon.core.users.sub.auth_google.user_info import GoogleUserInfo
from octopon.core.users.sub.auth_local.password_new_plain import PasswordNewPlain
from octopon.core.users.sub.email_verification.use_case.verify import (
    VerifyEmailVerificationAttemptArgs,
    VerifyEmailVerificationAttemptUseCase,
)
from octopon.core.users.sub.organisation.name import OrganisationName
from octopon.core.users.sub.organisation.sub.invite.note import InviteNote
from octopon.core.users.sub.organisation.sub.invite.summary import InviteSummary
from octopon.core.users.sub.organisation.sub.invite.use_case.create import (
    CreateInviteArgs,
    CreateInviteUseCase,
)
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.root import Membership
from octopon.core.users.sub.organisation.use_case.create import (
    CreateOrganisationArgs,
    CreateOrganisationUseCase,
)
from octopon.core.users.testing.apple import FakeAppleOauthClient
from octopon.core.users.testing.google import FakeGoogleOauthClient
from octopon.core.users.use_case.init_create_user_local import (
    InitCreateUserLocalArgs,
    InitCreateUserLocalUseCase,
)
from octopon.core.users.use_case.init_create_user_or_login_apple import (
    InitCreateUserOrLoginAppleArgs,
    InitCreateUserOrLoginAppleUseCase,
)
from octopon.core.users.use_case.init_create_user_or_login_google import (
    InitCreateUserOrLoginGoogleArgs,
    InitCreateUserOrLoginGoogleUseCase,
)

DEFAULT_EMAIL_ADDRESS: Final[EmailAddress] = EmailAddress("ada@example.com")
GRACE_EMAIL_ADDRESS: Final[EmailAddress] = EmailAddress("grace@example.com")
WITH_GOOGLE_APPLE: Final[OctoponGlobalProperties] = make_global_properties(
    auth_provider=OctoponAuthProvider.LOCAL_GOOGLE_APPLE
)
WITH_NOTIFICATIONS: Final[OctoponGlobalProperties] = make_global_properties(
    notifications_backend=OctoponNotificationsBackend.PUSH
)
DEFAULT_PASSWORD: Final[str] = "a-Strong-password-1"

_AUTH_TOKEN_SECRET: Final[str] = "a secret that is long enough for a test"

_UseCaseT = TypeVar("_UseCaseT", bound=UseCase[Any, Any, Any, Any, Any, Any, Any])
_ArgsT = TypeVar("_ArgsT", bound=UseCaseArgsBase)
_ResultT = TypeVar("_ResultT", bound=UseCaseResultBase | None)


class AsGuest:
    """Run a use case as nobody: no one is logged in."""


AS_GUEST: Final[AsGuest] = AsGuest()


class NeedsLoggedInUserError(Exception):
    """What the server answers with 401 before it gets to the use case."""


@functools.cache
def realm_codec_registry() -> RealmCodecRegistry:
    """The codecs of the core. Finding them takes a while, so every world has the same."""
    return ModuleExplorerRealmCodecRegistry.build_from_module_root(
        octopon.core, framework_run
    )


@functools.cache
def concept_registry() -> ConceptRegistry:
    """The concepts of the core, which every world has the same of too."""
    return ModuleExplorerConceptRegistry.build_from_module_root(octopon.core)


@functools.cache
def app_templates() -> AppTemplates:
    """The templates that we have. They do not change either."""
    return AppTemplates(find_up_the_dir_tree(Path(__file__).parent, "templates"))


async def _migrate(url: str) -> None:
    connection = make_postgres_connection(url)
    try:
        await connection.prepare()
    finally:
        await connection.dispose()


class World:
    """ThoughtForge for one test. See the module docs."""

    time: Final[FixedTimeProvider]
    global_properties: Final[OctoponGlobalProperties]
    ports: Final[OctoponPorts]
    email_sender: Final[RecordingEmailSender]
    notification_sender: Final[RecordingNotificationSender]
    google: Final[FakeGoogleOauthClient]
    apple: Final[FakeAppleOauthClient]
    invocation_recorder: Final[MutationInvocationRecorder]
    _realms: Final[RealmCodecRegistry]
    _user_ref_id: EntityId | None
    _auth_token_stamper: Final[AuthTokenStamper]

    def __init__(
        self,
        *,
        time: FixedTimeProvider,
        global_properties: OctoponGlobalProperties,
        ports: OctoponPorts,
        email_sender: RecordingEmailSender,
        notification_sender: RecordingNotificationSender,
        google: FakeGoogleOauthClient,
        apple: FakeAppleOauthClient,
        invocation_recorder: MutationInvocationRecorder,
        realms: RealmCodecRegistry,
        user_ref_id: EntityId | None,
    ) -> None:
        """Constructor. Use `World.open`, or the `world` fixture."""
        self.time = time
        self.global_properties = global_properties
        self.ports = ports
        self.email_sender = email_sender
        self.notification_sender = notification_sender
        self.google = google
        self.apple = apple
        self.invocation_recorder = invocation_recorder
        self._realms = realms
        self._user_ref_id = user_ref_id
        # Tokens are checked against the real clock, so they are stamped with it too.
        self._auth_token_stamper = AuthTokenStamper(_AUTH_TOKEN_SECRET, TimeProvider())

    @staticmethod
    @asynccontextmanager
    async def open(
        postgres_server: PostgresServer,
        *,
        time: FixedTimeProvider | None = None,
        global_properties: OctoponGlobalProperties | None = None,
        database_check: DatabaseCheck | None = None,
        realms: RealmCodecRegistry | None = None,
        bare: bool = False,
    ) -> AsyncIterator["World"]:
        """A world with a database of its own, which is gone when the test is done.

        With `bare` nobody has signed up yet. Whoever does first becomes its user.

        Pass `realms` for use cases that a test defines itself. Those of the core do not know
        what they take and give.
        """
        url = await postgres_server.database_from(
            await World._template(postgres_server, bare=bare)
        )
        try:
            async with World._on(
                url,
                time=time or FixedTimeProvider(),
                global_properties=global_properties or make_global_properties(),
                database_check=database_check,
                realms=realms or realm_codec_registry(),
            ) as world:
                yield world
        finally:
            await postgres_server.drop(url)

    @staticmethod
    async def _template(postgres_server: PostgresServer, *, bare: bool) -> str:
        """What each database is a copy of. It is made once for each server."""

        async def sign_up(url: str) -> None:
            async with World._on(
                url,
                time=FixedTimeProvider(),
                global_properties=make_global_properties(),
                database_check=None,
                realms=realm_codec_registry(),
            ) as world:
                await world.sign_up(GRACE_EMAIL_ADDRESS, name="Grace")
                await world.sign_up(DEFAULT_EMAIL_ADDRESS)

        migrated = await postgres_server.template("octopon_bare", _migrate)
        if bare:
            return migrated
        return await postgres_server.template(
            "octopon_seed", sign_up, based_on=migrated
        )

    @staticmethod
    @asynccontextmanager
    async def _on(
        url: str,
        *,
        time: FixedTimeProvider,
        global_properties: OctoponGlobalProperties,
        database_check: DatabaseCheck | None,
        realms: RealmCodecRegistry,
    ) -> AsyncIterator["World"]:
        """A world on a database that has every migration."""
        connection = make_postgres_connection(url)
        storage_engine = PostgresDomainStorageEngine.build_from_module_root(
            realms, connection, octopon.core, framework_run
        )
        email_sender = RecordingEmailSender()
        notification_sender = RecordingNotificationSender()
        google = FakeGoogleOauthClient()
        apple = FakeAppleOauthClient()
        folder = Path(tempfile.mkdtemp(prefix="octopon-world-"))
        try:
            async with storage_engine.get_unit_of_work() as uow:
                users = await uow.get_for(User).find_all()
            yield World(
                time=time,
                global_properties=global_properties,
                ports=OctoponPorts(
                    domain_storage_engine=storage_engine,
                    database_check=database_check or PostgresDatabaseCheck(connection),
                    email_sender=email_sender,
                    notification_sender=notification_sender,
                    app_source=GitAppSource(
                        folder / "appsources", author="ThoughtForge"
                    ),
                    app_templates=app_templates(),
                    google_oauth_client=google,
                    apple_oauth_client=apple,
                    run_bus=InMemoryRunBus(realms),
                    object_store=FolderObjectStore(folder / "runs"),
                ),
                email_sender=email_sender,
                notification_sender=notification_sender,
                google=google,
                apple=apple,
                invocation_recorder=UniquelyStampedMutationInvocationRecorder(
                    PersistentMutationInvocationRecorder(
                        PostgresMutationInvocationStorageEngine(realms, connection)
                    )
                ),
                realms=realms,
                user_ref_id=next(
                    (
                        it.ref_id
                        for it in users
                        if it.email_address == DEFAULT_EMAIL_ADDRESS
                    ),
                    None,
                ),
            )
        finally:
            await connection.dispose()
            shutil.rmtree(folder)

    @property
    def user_ref_id(self) -> EntityId:
        """The id of the user that use cases run as, unless told otherwise."""
        if self._user_ref_id is None:
            raise Exception("This world has no user yet")
        return self._user_ref_id

    async def user(self) -> User:
        """The user that use cases run as, as they are now."""
        async with self.uow() as uow:
            return await uow.get_for(User).load_by_id(self.user_ref_id)

    async def grace(self) -> User:
        """The other one who signed up already, who is not in any organisation."""
        async with self.uow() as uow:
            return await uow.get(UserRepository).load_by_email_address(
                GRACE_EMAIL_ADDRESS
            )

    async def sign_up(
        self,
        email_address: EmailAddress,
        *,
        name: str = "Ada",
        password: str = DEFAULT_PASSWORD,
        verify: bool = True,
    ) -> EntityId:
        """Sign somebody up, the way the web UI does. Returns their id.

        Where the instance verifies email addresses, they also enter the code that
        they were sent, unless `verify` is off.
        """
        result = await self.execute(
            InitCreateUserLocalUseCase,
            InitCreateUserLocalArgs(
                user_email_address=email_address,
                user_name=UserName(name),
                user_timezone=Timezone("Europe/London"),
                auth_password=PasswordNewPlain.from_raw(password),
                auth_password_repeat=PasswordNewPlain.from_raw(password),
            ),
            as_user=AS_GUEST,
        )
        if self._user_ref_id is None:
            self._user_ref_id = result.new_user.ref_id
        if verify and not result.new_user.verified:
            await self.execute(
                VerifyEmailVerificationAttemptUseCase,
                VerifyEmailVerificationAttemptArgs(
                    code=self.email_sender.last_code_to(email_address)
                ),
                as_user=result.new_user.ref_id,
            )
        return result.new_user.ref_id

    async def sign_up_with_google(self, who: GoogleUserInfo) -> EntityId:
        """Sign somebody up, or in, with Google. The instance has to have it."""
        self.google.who = who
        result = await self.execute(
            InitCreateUserOrLoginGoogleUseCase,
            InitCreateUserOrLoginGoogleArgs(
                code=OauthCode("a-code"),
                ready_url=SystemUrl("https://app.example.com/ready"),
                user_timezone=Timezone("Europe/London"),
            ),
            as_user=AS_GUEST,
        )
        return result.user.ref_id

    async def sign_up_with_apple(self, who: AppleUserInfo) -> EntityId:
        """Sign somebody up, or in, with Apple. The instance has to have it."""
        self.apple.who = who
        result = await self.execute(
            InitCreateUserOrLoginAppleUseCase,
            InitCreateUserOrLoginAppleArgs(
                code=OauthCode("a-code"),
                ready_url=SystemUrl("https://app.example.com/ready"),
                user_timezone=Timezone("Europe/London"),
                apple_user_json=None,
            ),
            as_user=AS_GUEST,
        )
        return result.user.ref_id

    async def create_organisation(
        self, name: str = "Analytical Engines", *, owner: EntityId | None = None
    ) -> EntityId:
        """An organisation of the world's user, unless told otherwise. Returns its id."""
        result = await self.execute(
            CreateOrganisationUseCase,
            CreateOrganisationArgs(name=OrganisationName(name)),
            as_user=owner,
        )
        return result.new_organisation.ref_id

    async def add_member(
        self,
        organisation_ref_id: EntityId,
        user_ref_id: EntityId,
        role: OrganisationRole = OrganisationRole.MEMBER,
    ) -> EntityId:
        """Put somebody in an organisation. Returns the id of their membership."""
        async with self.uow() as uow:
            membership = await uow.get_for(Membership).create(
                Membership.new_membership(
                    self.domain_context(),
                    organisation_ref_id=organisation_ref_id,
                    user_ref_id=user_ref_id,
                    role=role,
                )
            )
        return membership.ref_id

    async def invite(
        self,
        organisation_ref_id: EntityId,
        email_address: EmailAddress,
        role: OrganisationRole = OrganisationRole.MEMBER,
        *,
        note: str | None = None,
        as_user: EntityId | None = None,
    ) -> InviteSummary:
        """Invite somebody to an organisation, as its owner does."""
        result = await self.execute(
            CreateInviteUseCase,
            CreateInviteArgs(
                organisation_ref_id=organisation_ref_id,
                email_address=email_address,
                role=role,
                note=None if note is None else InviteNote(note),
            ),
            as_user=as_user,
        )
        return result.new_invite

    async def create_app(
        self,
        organisation_ref_id: EntityId,
        name: str = "Groceries",
        *,
        archived: bool = False,
    ) -> EntityId:
        """An app of an organisation that the world's user is in. Returns its id."""
        result = await self.execute(
            CreateAppUseCase,
            CreateAppArgs(
                organisation_ref_id=organisation_ref_id,
                name=AppName(name),
                description=None,
                template=AppTemplateName("empty"),
            ),
        )
        app_ref_id = result.new_app.ref_id
        if archived:
            await self.execute(
                ArchiveAppUseCase,
                ArchiveAppArgs(
                    organisation_ref_id=organisation_ref_id, ref_id=app_ref_id
                ),
            )
        return app_ref_id

    @asynccontextmanager
    async def uow(self) -> AsyncIterator[DomainUnitOfWork]:
        """A unit of work on what the world keeps, to set things up or check them."""
        async with self.ports.domain_storage_engine.get_unit_of_work() as uow:
            yield uow

    def domain_context(self) -> DomainContext:
        """A context to make and change entities with directly, at the world's time."""
        return make_domain_context(
            self.time.get_current_time(), f"user:{self.user_ref_id}"
        )

    def auth_token_ext(self, user_ref_id: EntityId | None = None) -> AuthTokenExt:
        """What somebody who is signed in has, the world's user unless told otherwise."""
        return self._auth_token_stamper.stamp_for_general_long(
            user_ref_id or self.user_ref_id
        ).to_ext()

    def verify_auth_token(self, auth_token_ext: AuthTokenExt) -> AuthToken:
        """What a token that a use case gave says, checked as the server checks it."""
        return self._auth_token_stamper.verify_auth_token_general(auth_token_ext)

    def use_case(self, use_case_type: type[_UseCaseT]) -> _UseCaseT:
        """A use case, put together the way the server does it."""
        needs: dict[str, Any] = {
            "ports": self.ports,
            "global_properties": self.global_properties,
            "time_provider": self.time,
            "realm_codec_registry": self._realms,
            "concept_registry": concept_registry(),
        }
        if issubclass(use_case_type, GuestReadonlyUseCase | LoggedInReadonlyUseCase):
            needs["invocation_reader"] = self.invocation_recorder
        else:
            needs["invocation_recorder"] = self.invocation_recorder
            needs["progress_reporter_factory"] = NoOpProgressReporterFactory()
        if not issubclass(use_case_type, BackgroundMutationUseCase):
            needs["auth_token_stamper"] = self._auth_token_stamper
        return use_case_type(**needs)

    async def execute(
        self,
        use_case_type: type[UseCase[Any, Any, Any, Any, Any, _ArgsT, _ResultT]],
        args: _ArgsT,
        *,
        as_user: EntityId | AsGuest | None = None,
    ) -> _ResultT:
        """Run a use case, as the world's user unless told otherwise.

        One that anybody can use runs as a guest if there is no user yet.
        """
        session = self._session(use_case_type, as_user)
        _, result = await self.use_case(use_case_type).execute(session, args)
        return cast(_ResultT, result)

    async def stream(
        self,
        use_case_type: type[
            LoggedInStreamingUseCase[Any, Any, Any, Any, Any, _ArgsT, _ResultT]
        ],
        args: _ArgsT,
        *,
        as_user: EntityId | AsGuest | None = None,
    ) -> AsyncGenerator[_ResultT, None]:
        """Follow something, as the world's user unless told otherwise."""
        session = self._session(use_case_type, as_user)
        use_case = self.use_case(use_case_type)
        async with aclosing(use_case.stream(session, args)) as results:
            async for result in results:
                yield result

    def _session(
        self,
        use_case_type: type[UseCase[Any, Any, Any, Any, Any, Any, Any]],
        as_user: EntityId | AsGuest | None,
    ) -> Any:  # type: ignore[explicit-any]
        """What the server gives a use case to know who it runs for."""
        token = None
        user_ref_id = as_user or self._user_ref_id
        if isinstance(user_ref_id, EntityId):
            token = self.auth_token_ext(user_ref_id)
        if issubclass(use_case_type, BackgroundMutationUseCase):
            return EmptySession()
        elif issubclass(use_case_type, GuestMutationUseCase | GuestReadonlyUseCase):
            return OctoponGuestSession(
                make_component_properties(), TraceId.new(), token
            )
        elif issubclass(
            use_case_type, LoggedInMutationUseCase | LoggedInReadonlyUseCase
        ):
            if token is None:
                raise NeedsLoggedInUserError(
                    f"{use_case_type.__name__} needs a logged in user"
                )
            return OctoponLoggedInSession(
                make_component_properties(), TraceId.new(), token
            )
        else:
            raise Exception(f"No world can run a {use_case_type.__name__}")


# What the `make_world` fixture is. It takes what `World.open` does after the server.
MakeWorld = Callable[..., AbstractAsyncContextManager[World]]
