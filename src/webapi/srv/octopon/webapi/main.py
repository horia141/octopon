"""The server."""

# Wiring: builds the server from its config, migrates the database, and serves it.

import asyncio
import logging
import sys

import octopon.core
import octopon.webapi.config
from jupiter.framework.auth.auth_token_stamper import AuthTokenStamper
from jupiter.framework.concepts.standard import ModuleExplorerConceptRegistry
from jupiter.framework.mutation_inovcation.recorders.impl.postgres import (
    PostgresMutationInvocationStorageEngine,
)
from jupiter.framework.mutation_inovcation.recorders.persistent import (
    PersistentMutationInvocationRecorder,
)
from jupiter.framework.progress_reporter.reporters.websocket import (
    WebsocketProgressReporterFactory,
)
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.storage.postgres.connection import PostgresConnection
from jupiter.framework.storage.postgres.storage_engine import (
    PostgresDomainStorageEngine,
)
from jupiter.framework.telemetry.local.local import LocalTelemetry
from jupiter.framework.time_provider import PerRequestTimeProvider
from octopon.core.config import (
    OctoponGlobalProperties,
    OctoponPorts,
    build_global_properties,
)
from octopon.core.health.impl.postgres_database_check import PostgresDatabaseCheck
from octopon.webapi.config import (
    OctoponWebApiAppForm,
    OctoponWebApiProperties,
    build_web_api_properties,
)

LOGGER = logging.getLogger(__name__)


async def serve(
    global_properties: OctoponGlobalProperties,
    service_properties: OctoponWebApiProperties,
    connection: PostgresConnection,
) -> None:
    """Migrate the database, and serve until told to stop."""
    await connection.prepare()
    time_provider = PerRequestTimeProvider()
    codecs = ModuleExplorerRealmCodecRegistry.build_from_module_root(octopon.core)
    mutation_log = PostgresMutationInvocationStorageEngine(codecs, connection)
    await mutation_log.initialize()
    domain_storage = PostgresDomainStorageEngine.build_from_module_root(
        codecs, connection, octopon.core
    )
    await domain_storage.initialize()

    app_form = OctoponWebApiAppForm.build_from_module_root(
        OctoponPorts(
            domain_storage_engine=domain_storage,
            database_check=PostgresDatabaseCheck(connection),
        ),
        global_properties,
        service_properties,
        time_provider,
        codecs,
        ModuleExplorerConceptRegistry.build_from_module_root(octopon.core),
        PersistentMutationInvocationRecorder(mutation_log),
        WebsocketProgressReporterFactory(),
        AuthTokenStamper(service_properties.auth_token_secret, time_provider),
        octopon.webapi.config,
        octopon.core,
    )
    await app_form.run(sys.argv)


def main() -> None:
    """Run the server until it is told to stop, or with --only-migrate, not at all."""
    LocalTelemetry().prepare()
    global_properties = build_global_properties()
    service_properties = build_web_api_properties(global_properties)
    LOGGER.info(
        "%s %s in universe %s, environment %s, instance %s",
        global_properties.public_name,
        global_properties.version,
        global_properties.universe,
        global_properties.env,
        global_properties.instance,
    )

    connection = PostgresConnection(
        PostgresConnection.Config(
            service_properties.postgres_db_url,
            service_properties.alembic_ini_path,
            service_properties.alembic_migrations_path,
        )
    )
    with asyncio.Runner() as runner:
        try:
            if "--only-migrate" in sys.argv:
                runner.run(connection.prepare())
                LOGGER.info("The database has every migration")
            else:
                runner.run(serve(global_properties, service_properties, connection))
        except KeyboardInterrupt:
            LOGGER.info("Stopped")
        finally:
            # On its own, as what stops the server also cancels everything it still does.
            runner.run(connection.dispose())


if __name__ == "__main__":
    main()
