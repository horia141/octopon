"""Whether Postgres works."""

import asyncio
import logging
from typing import Final

from jupiter.framework.storage.postgres.connection import PostgresConnection
from octopon.core.health.database_check import DatabaseCheck
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

LOGGER = logging.getLogger(__name__)

_TIMEOUT_SECONDS: Final[float] = 5.0


class PostgresDatabaseCheck(DatabaseCheck):
    """Finds out whether Postgres works."""

    _connection: Final[PostgresConnection]
    _timeout_seconds: Final[float]
    _abandoned: Final[set[asyncio.Task[None]]]

    def __init__(
        self,
        connection: PostgresConnection,
        timeout_seconds: float = _TIMEOUT_SECONDS,
    ) -> None:
        """Constructor."""
        self._connection = connection
        self._timeout_seconds = timeout_seconds
        self._abandoned = set()

    async def works(self) -> bool:
        """Read something, and give up on it if that takes too long."""
        reading = asyncio.create_task(self._read())
        # Not `asyncio.timeout`, which waits for what it cancels to end. The driver ends only once
        # Postgres says that it stopped, and one that hangs never does.
        done, _ = await asyncio.wait({reading}, timeout=self._timeout_seconds)
        if not done:
            self._abandoned.add(reading)
            reading.add_done_callback(self._abandoned.discard)
            reading.cancel()
            LOGGER.warning("The database did not answer in time")
            return False
        try:
            reading.result()
        except (OSError, SQLAlchemyError) as err:
            LOGGER.warning("The database does not work: %r", err)
            return False
        return True

    async def _read(self) -> None:
        """Read which migration the database is at, which there is once it is set up."""
        async with self._connection.sql_engine.connect() as connection:
            await connection.execute(text("SELECT version_num FROM alembic_version"))
