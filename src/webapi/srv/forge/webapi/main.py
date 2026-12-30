"""The server."""

# Wiring: builds the server from its config, migrates the database, and serves it.

import asyncio
import logging
import sys
from pathlib import Path

import forge.core
import forge.webapi.commands
from forge.core.build_global_properties import build_global_properties
from forge.core.build_postgres_connection import build_postgres_connection
from forge.core.global_properties import ForgeGlobalProperties
from forge.core.health.impl.postgres_database_check import PostgresDatabaseCheck
from forge.core.load_config_files import load_config_files
from forge.core.ports import ForgePorts
from forge.webapi.app_form import ForgeWebApiAppForm
from forge.webapi.build_service_properties import build_service_properties
from forge.webapi.service_properties import ForgeWebApiProperties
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

LOGGER = logging.getLogger(__name__)


async def serve(
    global_properties: ForgeGlobalProperties,
    service_properties: ForgeWebApiProperties,
    connection: PostgresConnection,
) -> None:
    """Migrate the database, and serve until told to stop."""
    await connection.prepare()
    time_provider = PerRequestTimeProvider()
    codecs = ModuleExplorerRealmCodecRegistry.build_from_module_root(forge.core)
    mutation_log = PostgresMutationInvocationStorageEngine(codecs, connection)
    await mutation_log.initialize()
    domain_storage = PostgresDomainStorageEngine.build_from_module_root(
        codecs, connection, forge.core
    )
    await domain_storage.initialize()

    app_form = ForgeWebApiAppForm.build_from_module_root(
        ForgePorts(
            domain_storage_engine=domain_storage,
            database_check=PostgresDatabaseCheck(connection),
        ),
        global_properties,
        service_properties,
        time_provider,
        codecs,
        ModuleExplorerConceptRegistry.build_from_module_root(forge.core),
        PersistentMutationInvocationRecorder(mutation_log),
        WebsocketProgressReporterFactory(),
        AuthTokenStamper(service_properties.auth_token_secret, time_provider),
        forge.webapi.commands,
        forge.core,
    )
    await app_form.run(sys.argv)


def main() -> None:
    """Run the server until it is told to stop."""
    LocalTelemetry().prepare()
    load_config_files(Path(__file__).parent)
    global_properties = build_global_properties()
    service_properties = build_service_properties(global_properties.env)
    LOGGER.info(
        "%s %s in universe %s, environment %s, instance %s",
        global_properties.public_name,
        global_properties.version,
        global_properties.universe,
        global_properties.env.value,
        global_properties.instance,
    )

    connection = build_postgres_connection(service_properties.postgres_db_url)
    with asyncio.Runner() as runner:
        try:
            runner.run(serve(global_properties, service_properties, connection))
        except KeyboardInterrupt:
            LOGGER.info("Stopped")
        finally:
            # On its own, as what stops the server also cancels everything it still does.
            runner.run(connection.dispose())


if __name__ == "__main__":
    main()
