"""Tests for the world that the tests of the core run in."""

import octopon.core
import pytest
from jupiter.framework import run as framework_run
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.mutation_id import MutationId
from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.base.trace_id import TraceId
from jupiter.framework.mutation_inovcation.invocation_record import (
    MutationInvocationRecord,
)
from jupiter.framework.mutation_inovcation.recorders.impl.postgres import (
    PostgresMutationInvocationStorageEngine,
)
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.run.impl.postgres_lease_repository import build_run_lease_table
from jupiter.framework.run.impl.postgres_segment_repository import (
    build_run_segment_table,
)
from jupiter.framework.storage.postgres.storage_engine import (
    PostgresDomainStorageEngine,
)
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from jupiter.framework.testing.postgres_server import PostgresServer
from octopon.core.common.email_address import EmailAddress
from octopon.core.config import OctoponLoggedInReadonlyUseCase
from octopon.core.health.use_case.health_check import HealthCheckArgs
from octopon.core.testing.config import make_postgres_connection
from octopon.core.testing.world import (
    AS_GUEST,
    DEFAULT_EMAIL_ADDRESS,
    AsGuest,
    MakeWorld,
    World,
    realm_codec_registry,
)
from octopon.core.users.name import UserName
from octopon.core.users.root import User
from octopon.core.users.use_case.load_top_level_info import (
    LoadTopLevelInfoArgs,
    LoadTopLevelInfoUseCase,
)
from sqlalchemy import Connection, MetaData


def _tables(connection: Connection) -> dict[str, list[tuple[object, ...]]]:
    """What the columns, keys and unique indexes of each table are."""
    metadata = MetaData()
    metadata.reflect(connection)
    return {
        table.name: [
            *((c.name, str(c.type), c.nullable, c.primary_key) for c in table.columns),
            *sorted(
                (str(i.name), *(c.name for c in i.columns))
                for i in table.indexes
                if i.unique
            ),
        ]
        for table in metadata.sorted_tables
    }


def _columns(connection: Connection) -> dict[str, set[tuple[object, ...]]]:
    """What the columns of each table are."""
    metadata = MetaData()
    metadata.reflect(connection)
    return {
        table.name: {
            (c.name, str(c.type), c.nullable, c.primary_key) for c in table.columns
        }
        for table in metadata.sorted_tables
    }


def _references(connection: Connection) -> set[tuple[str, str]]:
    """Which columns are the id of something in another table."""
    metadata = MetaData()
    metadata.reflect(connection)
    return {
        (f"{table.name}.{column.name}", key.target_fullname)
        for table in metadata.sorted_tables
        for column in table.columns
        for key in column.foreign_keys
    }


async def test_the_migrations_make_what_the_framework_keeps_its_log_in(
    postgres_server: PostgresServer,
) -> None:
    """The same tables as the framework would make by itself, and they can be used."""
    migrated = make_postgres_connection(await postgres_server.database_from())
    by_itself = make_postgres_connection(await postgres_server.database_from())
    codecs = ModuleExplorerRealmCodecRegistry.build_from_module_root(octopon.core)
    record = MutationInvocationRecord.build_success(
        TraceId.new(),
        MutationId.new(),
        Timestamp.from_components(2026, 12, 30, 9, 0),
        "guest",
        "test@1",
        "SomethingUseCase",
        {"a": 1},
    )
    try:
        await migrated.prepare()
        # Nothing is left to do the second time.
        await migrated.prepare()
        engine = PostgresMutationInvocationStorageEngine(codecs, migrated)
        await engine.initialize()
        async with engine.get_unit_of_work() as uow:
            log = uow.mutation_invocation_record_repository
            await log.create(record)
            assert await log.find_all([record.mutation_id]) == [record]

        unmigrated = PostgresMutationInvocationStorageEngine(codecs, by_itself)
        async with unmigrated.get_unit_of_work():
            pass
        async with by_itself.sql_engine.begin() as connection:
            await connection.run_sync(unmigrated._metadata.create_all)
            expected = await connection.run_sync(_tables)
        async with migrated.sql_engine.connect() as connection:
            tables = await connection.run_sync(_tables)
        assert expected
        assert {name: tables.get(name) for name in expected} == expected
    finally:
        await migrated.dispose()
        await by_itself.dispose()


async def test_the_migrations_make_what_the_entities_are_kept_in(
    postgres_server: PostgresServer,
) -> None:
    """Each table has the columns that its entity needs, and nothing else.

    Only the migrations know which of them are unique, and what the ids are of that are
    not of its parent.
    """
    by_itself = make_postgres_connection(await postgres_server.database_from())
    migrated = make_postgres_connection(await postgres_server.database_from())
    engine = PostgresDomainStorageEngine.build_from_module_root(
        realm_codec_registry(), by_itself, octopon.core, framework_run
    )
    try:
        await migrated.prepare()
        async with engine.get_unit_of_work() as uow:
            for entity_type in engine._entity_repository_factories:
                uow.get_for(entity_type)  # type: ignore[type-var]
        build_run_segment_table(engine._metadata)
        build_run_lease_table(engine._metadata)
        async with by_itself.sql_engine.begin() as connection:
            await connection.run_sync(engine._metadata.create_all)
            expected = await connection.run_sync(_columns)
            expected_references = await connection.run_sync(_references)
        async with migrated.sql_engine.connect() as connection:
            columns = await connection.run_sync(_columns)
            references = await connection.run_sync(_references)
        assert {"user", "run", "run_segment", "run_lease"} <= expected.keys()
        assert {name: columns.get(name) for name in expected} == expected
        assert expected_references
        assert expected_references <= references
    finally:
        await migrated.dispose()
        await by_itself.dispose()


async def test_somebody_has_signed_up_in_a_world_and_others_can(world: World) -> None:
    """A use case runs as the first of them, unless the test says who."""
    ada = await world.user()
    bob = await world.sign_up(EmailAddress("bob@example.com"), name="Bob")

    async def who(as_user: EntityId | AsGuest | None = None) -> User | None:
        result = await world.execute(
            LoadTopLevelInfoUseCase, LoadTopLevelInfoArgs(), as_user=as_user
        )
        return result.user

    assert ada.email_address == DEFAULT_EMAIL_ADDRESS
    assert await who() == ada
    assert await who(ada.ref_id) == ada
    assert (await who(bob) or ada).name == UserName("Bob")
    assert await who(AS_GUEST) is None


async def test_nobody_has_signed_up_in_a_bare_world(make_world: MakeWorld) -> None:
    """Until somebody does, and then the world is theirs."""
    async with make_world(bare=True) as world:
        with pytest.raises(Exception, match="no user yet"):
            await world.user()
        bob = await world.sign_up(EmailAddress("bob@example.com"), name="Bob")
        assert world.user_ref_id == bob


async def test_what_is_changed_directly_is_changed_by_the_user(world: World) -> None:
    """At the time that it is in the world."""
    world.time.advance(days=1)
    context = world.domain_context()
    assert context.action_timestamp == world.time.get_current_time()
    assert context.context_str == f"user:{world.user_ref_id}"


class _NobodysUseCase(OctoponLoggedInReadonlyUseCase[HealthCheckArgs, None]):
    """One that is for a user."""


async def test_what_is_for_a_user_is_not_run_by_a_guest(world: World) -> None:
    """Rather than that a test finds out from an error about a missing token."""
    with pytest.raises(Exception, match="_NobodysUseCase needs a logged in user"):
        await world.execute(_NobodysUseCase, HealthCheckArgs(), as_user=AS_GUEST)


async def test_time_stands_still_in_a_world_and_each_has_its_own(
    make_world: MakeWorld,
) -> None:
    """What one test does to it, or to the database, no other test sees."""
    async with make_world() as one, make_world() as other:
        one.time.advance(days=1)
        assert other.time.get_current_time() == DEFAULT_TEST_TIME
        record = MutationInvocationRecord.build_success(
            TraceId.new(),
            MutationId.new(),
            one.time.get_current_time(),
            "guest",
            "test@1",
            "SomethingUseCase",
            {},
        )
        await one.invocation_recorder.record(record)
        ids = [record.mutation_id]
        assert await one.invocation_recorder.find_all_invocation_records(ids)
        assert not await other.invocation_recorder.find_all_invocation_records(ids)
