"""Tests for the world that the tests of the core run in."""

import octopon.core
import pytest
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
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from jupiter.framework.testing.postgres_server import PostgresServer
from octopon.core.config import OctoponLoggedInReadonlyUseCase
from octopon.core.health.use_case.health_check import HealthCheckArgs
from octopon.core.testing.config import make_postgres_connection
from octopon.core.testing.world import MakeWorld, World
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


class _NobodysUseCase(OctoponLoggedInReadonlyUseCase[HealthCheckArgs, None]):
    """One that is for a user."""


async def test_nobody_is_logged_in_unless_the_test_says_who(world: World) -> None:
    """Rather than that a test finds out from an error about a missing token."""
    with pytest.raises(Exception, match="_NobodysUseCase needs a user"):
        await world.execute(_NobodysUseCase, HealthCheckArgs())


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
