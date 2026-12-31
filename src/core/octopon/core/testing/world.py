"""The world that the tests of the core run in: a real database, and a clock that stands still.

A test gets one from the `world` fixture, and runs a use case in it the way the server would:

    result = await world.execute(HealthCheckUseCase, HealthCheckArgs())

Nothing of ours is replaced. Only what is outside of ThoughtForge is, and time, which moves when a
test moves it (`world.time`). Each world has a database of its own. It is a copy of one with every
migration, which takes much less time than to migrate one.

There are no users yet, so a use case is run by somebody who is not logged in, unless the test says
who they are with `as_user`.
"""

import functools
from collections.abc import AsyncIterator, Callable
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from typing import Any, Final, TypeVar, cast

import octopon.core
from jupiter.framework.auth.auth_token_stamper import AuthTokenStamper
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.trace_id import TraceId
from jupiter.framework.concepts.registry import ConceptRegistry
from jupiter.framework.concepts.standard import ModuleExplorerConceptRegistry
from jupiter.framework.mutation_inovcation.recorder import MutationInvocationRecorder
from jupiter.framework.mutation_inovcation.recorders.impl.postgres import (
    PostgresMutationInvocationStorageEngine,
)
from jupiter.framework.mutation_inovcation.recorders.persistent import (
    PersistentMutationInvocationRecorder,
)
from jupiter.framework.progress_reporter.reporters.noop import (
    NoOpProgressReporterFactory,
)
from jupiter.framework.realm.realm import RealmCodecRegistry
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.storage.postgres.storage_engine import (
    PostgresDomainStorageEngine,
)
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
    UseCase,
)
from jupiter.framework.use_case_io import UseCaseArgsBase, UseCaseResultBase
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
    make_global_properties,
    make_postgres_connection,
)

_AUTH_TOKEN_SECRET: Final[str] = "a secret that is long enough for a test"

_UseCaseT = TypeVar("_UseCaseT", bound=UseCase[Any, Any, Any, Any, Any, Any, Any])
_ArgsT = TypeVar("_ArgsT", bound=UseCaseArgsBase)
_ResultT = TypeVar("_ResultT", bound=UseCaseResultBase | None)


@functools.cache
def realm_codec_registry() -> RealmCodecRegistry:
    """The codecs of the core. Finding them takes a while, so every world has the same."""
    return ModuleExplorerRealmCodecRegistry.build_from_module_root(octopon.core)


@functools.cache
def concept_registry() -> ConceptRegistry:
    """The concepts of the core, which every world has the same of too."""
    return ModuleExplorerConceptRegistry.build_from_module_root(octopon.core)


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
    invocation_recorder: Final[MutationInvocationRecorder]
    _realms: Final[RealmCodecRegistry]
    _auth_token_stamper: Final[AuthTokenStamper]

    def __init__(
        self,
        *,
        time: FixedTimeProvider,
        global_properties: OctoponGlobalProperties,
        ports: OctoponPorts,
        invocation_recorder: MutationInvocationRecorder,
        realms: RealmCodecRegistry,
    ) -> None:
        """Constructor. Use `World.open`, or the `world` fixture."""
        self.time = time
        self.global_properties = global_properties
        self.ports = ports
        self.invocation_recorder = invocation_recorder
        self._realms = realms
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
    ) -> AsyncIterator["World"]:
        """A world with a database of its own, which is gone when the test is done.

        Pass `realms` for use cases that a test defines itself. Those of the core do not know
        what they take and give.
        """
        # It is made once for each server, and is there already for all other worlds.
        migrated = await postgres_server.template("octopon", _migrate)
        url = await postgres_server.database_from(migrated)
        connection = make_postgres_connection(url)
        realms = realms or realm_codec_registry()
        try:
            yield World(
                time=time or FixedTimeProvider(),
                global_properties=global_properties or make_global_properties(),
                ports=OctoponPorts(
                    domain_storage_engine=PostgresDomainStorageEngine.build_from_module_root(
                        realms, connection, octopon.core
                    ),
                    database_check=database_check or PostgresDatabaseCheck(connection),
                ),
                invocation_recorder=UniquelyStampedMutationInvocationRecorder(
                    PersistentMutationInvocationRecorder(
                        PostgresMutationInvocationStorageEngine(realms, connection)
                    )
                ),
                realms=realms,
            )
        finally:
            await connection.dispose()
            await postgres_server.drop(url)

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
        as_user: EntityId | None = None,
    ) -> _ResultT:
        """Run a use case, as this user, or as somebody who is not logged in."""
        token = None
        if as_user is not None:
            token = self._auth_token_stamper.stamp_for_general_long(as_user).to_ext()
        session: Any
        if issubclass(use_case_type, BackgroundMutationUseCase):
            session = EmptySession()
        elif issubclass(use_case_type, GuestMutationUseCase | GuestReadonlyUseCase):
            session = OctoponGuestSession(
                make_component_properties(), TraceId.new(), token
            )
        elif issubclass(
            use_case_type, LoggedInMutationUseCase | LoggedInReadonlyUseCase
        ):
            if token is None:
                raise Exception(f"{use_case_type.__name__} needs a user: say `as_user`")
            session = OctoponLoggedInSession(
                make_component_properties(), TraceId.new(), token
            )
        else:
            raise Exception(f"No world can run a {use_case_type.__name__}")
        _, result = await self.use_case(use_case_type).execute(session, args)
        return cast(_ResultT, result)


# What the `make_world` fixture is. It takes what `World.open` does after the server.
MakeWorld = Callable[..., AbstractAsyncContextManager[World]]
