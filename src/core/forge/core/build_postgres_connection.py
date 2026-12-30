"""The database of ThoughtForge."""

from pathlib import Path
from typing import Final

from jupiter.framework.sqlalchemy_async_url import normalized_async_sqlalchemy_db_url
from jupiter.framework.storage.postgres.connection import PostgresConnection

_MIGRATIONS: Final[Path] = Path(__file__).resolve().parents[2] / "migrations"


def build_postgres_connection(url: str) -> PostgresConnection:
    """A connection to the database at a URL. Preparing it applies our migrations."""
    return PostgresConnection(
        PostgresConnection.Config(
            postgres_db_url=normalized_async_sqlalchemy_db_url(
                url, async_engine_scheme="postgresql+asyncpg", label="Postgres"
            ),
            alembic_ini_path=_MIGRATIONS / "alembic.ini",
            alembic_migrations_path=_MIGRATIONS,
        )
    )
