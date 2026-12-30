"""Tests for how ThoughtForge configures the framework."""

import os
from pathlib import Path
from unittest.mock import Mock

import octopon.core
import pytest
from jupiter.framework.auth.auth_token_ext import AuthTokenExt
from jupiter.framework.auth.auth_token_stamper import AuthTokenStamper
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
from jupiter.framework.testing.postgres_server import PostgresServer
from jupiter.framework.time_provider import TimeProvider
from jupiter.framework.use_case import GuestReadonlyContext, GuestSession
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from jupiter.framework.value import EnumValue
from octopon.core.config import (
    OctoponComponentProperties,
    OctoponGlobalProperties,
    OctoponGuestReadonlyUseCase,
    build_global_properties,
    build_postgres_connection,
    load_config_files,
    required_variable,
)
from octopon.core.env import Env
from octopon.core.instance import Instance
from octopon.core.testing.config import make_global_properties
from octopon.core.universe import Universe
from sqlalchemy import Connection, MetaData

_STAMPER = AuthTokenStamper("a secret that is long enough for a test", TimeProvider())
_USER = EntityId("7")


@pytest.mark.parametrize(
    ("only_for", "excluded", "allowed"),
    [
        (None, None, True),
        ([Env.LOCAL, Env.STAGING], None, True),
        ([Env.PRODUCTION], None, False),
        (None, [Env.PRODUCTION], True),
        (None, [Env.LOCAL], False),
        ([Env.LOCAL], [Env.LOCAL], False),
    ],
)
def test_allows_what_is_for_its_environment(
    only_for: list[EnumValue] | None, excluded: list[EnumValue] | None, allowed: bool
) -> None:
    """And what does not say what it is for."""
    assert make_global_properties().allows(only_for, excluded) == allowed


def test_history_has_its_name_and_version() -> None:
    """So that a change can be traced to a release."""
    properties = OctoponComponentProperties("webapi", "1.2.3")
    assert properties.as_event_source() == "webapi@1.2.3"


def test_every_program_can_do_everything() -> None:
    """Whatever it is asked."""
    properties = OctoponComponentProperties("webapi", "1.2.3")
    assert properties.allows(None, None)
    assert properties.allows([Env.LOCAL], [Env.LOCAL])


@pytest.fixture()
def package(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Where the code of a program is, a few folders below its config.

    What gets read goes into an environment that is thrown away.
    """
    monkeypatch.setattr(os, "environ", os.environ.copy())
    for name in ("SHARED", "OWN", "KEY"):
        os.environ.pop(name, None)
    (tmp_path / "Config.global").write_text('SHARED="for all"\n')
    (tmp_path / "program/code").mkdir(parents=True)
    (tmp_path / "program/Config.project").write_text("OWN=1\nKEY=FAKEFAKE\n")
    return tmp_path / "program/code"


def test_reads_what_is_shared_and_what_is_its_own(package: Path) -> None:
    """Without a secret file, a key is a fake one."""
    load_config_files(package)
    assert os.environ["SHARED"] == "for all"
    assert os.environ["OWN"] == "1"
    assert os.environ["KEY"] == "FAKEFAKE"


def test_what_is_set_wins(package: Path) -> None:
    """Over both of the files that are in git."""
    os.environ["SHARED"] = "mine"
    os.environ["OWN"] = "2"
    load_config_files(package)
    assert os.environ["SHARED"] == "mine"
    assert os.environ["OWN"] == "2"


def test_a_real_key_wins(package: Path) -> None:
    """Over the fake one, and only that."""
    (package.parent / "Config.project.secret").write_text("KEY=real\n")
    load_config_files(package)
    assert os.environ["KEY"] == "real"
    assert os.environ["OWN"] == "1"


def test_a_required_variable_is_given_as_it_is(monkeypatch: pytest.MonkeyPatch) -> None:
    """As it is."""
    monkeypatch.setenv("SOMETHING", " a=b ")
    assert required_variable("SOMETHING") == " a=b "


def test_a_required_variable_cannot_be_missing_or_empty(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """And says what that is."""
    monkeypatch.delenv("SOMETHING", raising=False)
    with pytest.raises(ValueError, match="SOMETHING is not set"):
        required_variable("SOMETHING")
    monkeypatch.setenv("SOMETHING", "")
    with pytest.raises(ValueError, match="SOMETHING is not set"):
        required_variable("SOMETHING")


def test_global_properties_are_read_from_the_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Every part of it."""
    for name, value in {
        "PUBLIC_NAME": "ThoughtForge",
        "DESCRIPTION": "A tool",
        "UNIVERSE": "thoughtforge",
        "ENV": "staging",
        "INSTANCE": "main",
        "VERSION": "1.2.3",
    }.items():
        monkeypatch.setenv(name, value)
    assert build_global_properties() == OctoponGlobalProperties(
        public_name="ThoughtForge",
        description="A tool",
        universe=Universe("thoughtforge"),
        env=Env.STAGING,
        instance=Instance("main"),
        version="1.2.3",
    )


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
    migrated = build_postgres_connection(await postgres_server.database_from())
    by_itself = build_postgres_connection(await postgres_server.database_from())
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


@use_case_args
class _WhoArgs(UseCaseArgsBase):
    """Nothing."""


@use_case_result
class _WhoResult(UseCaseResultBase):
    """Who asked."""

    user_ref_id: EntityId | None


class _WhoUseCase(OctoponGuestReadonlyUseCase[_WhoArgs, _WhoResult]):
    """Say who asks."""

    async def _execute(
        self, context: GuestReadonlyContext, args: _WhoArgs
    ) -> _WhoResult:
        token = context.auth_token
        return _WhoResult(None if token is None else token.user_ref_id)


@pytest.mark.parametrize("user", [None, _USER])
async def test_a_guest_use_case_knows_who_asks(user: EntityId | None) -> None:
    """Somebody who is signed in, or anybody."""
    use_case = _WhoUseCase(
        ports=Mock(),
        global_properties=make_global_properties(),
        time_provider=TimeProvider(),
        realm_codec_registry=Mock(),
        concept_registry=Mock(),
        invocation_reader=Mock(),
        auth_token_stamper=_STAMPER,
    )
    token: AuthTokenExt | None = None
    if user is not None:
        token = _STAMPER.stamp_for_general_long(user).to_ext()
    _, result = await use_case.execute(
        GuestSession(OctoponComponentProperties("test", "1"), TraceId.new(), token),
        _WhoArgs(),
    )
    assert result.user_ref_id == user
