"""Migrating the database, without serving anything."""

# Wiring: connects to the database that the config says, and migrates it.

import asyncio
import logging
from pathlib import Path

from forge.core.build_global_properties import build_global_properties
from forge.core.build_postgres_connection import build_postgres_connection
from forge.core.load_config_files import load_config_files
from forge.webapi.build_service_properties import build_service_properties
from jupiter.framework.telemetry.local.local import LocalTelemetry

LOGGER = logging.getLogger(__name__)


async def main() -> None:
    """Migrate the database."""
    LocalTelemetry().prepare()
    load_config_files(Path(__file__).parent)
    service_properties = build_service_properties(build_global_properties().env)
    connection = build_postgres_connection(service_properties.postgres_db_url)
    try:
        await connection.prepare()
    finally:
        await connection.dispose()
    LOGGER.info("The database has every migration")


if __name__ == "__main__":
    asyncio.run(main())
