"""Tests for whether Postgres works."""

import asyncio
import contextlib
from collections.abc import AsyncIterator

import pytest
from forge.core.build_postgres_connection import build_postgres_connection
from forge.core.health.impl.postgres_database_check import PostgresDatabaseCheck
from jupiter.framework.storage.postgres.connection import PostgresConnection
from jupiter.framework.testing.postgres_server import PostgresServer


@pytest.fixture()
async def connection(
    postgres_server: PostgresServer,
) -> AsyncIterator[PostgresConnection]:
    """A connection to an empty database."""
    url = await postgres_server.database_from()
    connection = build_postgres_connection(url)
    yield connection
    await connection.dispose()
    await postgres_server.drop(url)


async def test_works_once_it_is_set_up(connection: PostgresConnection) -> None:
    """And not before that, although there is something to connect to."""
    check = PostgresDatabaseCheck(connection)
    assert not await check.works()
    await connection.prepare()
    assert await check.works()


async def test_does_not_work_when_nobody_answers() -> None:
    """Nothing listens there."""
    connection = build_postgres_connection("postgresql://a:b@127.0.0.1:1/c")
    assert not await PostgresDatabaseCheck(connection).works()


async def test_does_not_wait_for_one_that_hangs(
    postgres_server: PostgresServer, connection: PostgresConnection
) -> None:
    """It answers at first, and then not even that it stopped what it was asked to stop."""
    await connection.prepare()
    direct = connection.sql_engine.url
    answers = asyncio.Event()
    answers.set()

    async def forward(
        reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        with contextlib.suppress(ConnectionError):
            while some := await reader.read(65536):
                await answers.wait()
                writer.write(some)
        writer.close()

    async def connect_through(
        reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        # The Postgres of the tests may have only a socket, in the folder that its URL gives.
        if folder := direct.query.get("host"):
            socket = f"{folder}/.s.PGSQL.{direct.port or 5432}"
            there = await asyncio.open_unix_connection(socket)
        else:
            there = await asyncio.open_connection(direct.host, direct.port)
        await asyncio.gather(forward(reader, there[1]), forward(there[0], writer))

    server = await asyncio.start_server(connect_through, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]
    through = build_postgres_connection(
        direct.set(host="127.0.0.1", port=port, query={}).render_as_string(
            hide_password=False
        )
    )
    check = PostgresDatabaseCheck(through, timeout_seconds=0.5)
    try:
        assert await check.works()
        answers.clear()
        async with asyncio.timeout(5):
            assert not await check.works()
        answers.set()
        assert await check.works()
    finally:
        answers.set()
        await through.dispose()
        server.close()
