"""The program that takes over what people changed at Google."""

# Wiring: builds the program from its config, and runs it.

import asyncio
import logging
import sys

import octopon.core
import octopon.webapi_sync_google_user_data_do_all.config
from jupiter.framework.concepts.standard import ModuleExplorerConceptRegistry
from jupiter.framework.mutation_inovcation.recorders.impl.postgres import (
    PostgresMutationInvocationStorageEngine,
)
from jupiter.framework.mutation_inovcation.recorders.persistent import (
    PersistentMutationInvocationRecorder,
)
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.storage.postgres.connection import PostgresConnection
from jupiter.framework.storage.postgres.storage_engine import (
    PostgresDomainStorageEngine,
)
from jupiter.framework.telemetry.local.local import LocalTelemetry
from jupiter.framework.time_provider import CronRunTimeProvider
from octopon.core.config import OctoponPorts, build_global_properties
from octopon.core.health.impl.postgres_database_check import PostgresDatabaseCheck
from octopon.core.notifications.impl.noop import NoOpNotificationSender
from octopon.core.users.sub.auth_google.oauth_client import GoogleOauthClient
from octopon.core.users.sub.auth_google.use_case.sync_user_data_do_all import (
    SyncGoogleUserDataDoAllUseCase,
)
from octopon.core.users.sub.email_verification.impl.noop import NoOpEmailSender
from octopon.webapi_sync_google_user_data_do_all.config import (
    OctoponExceptionHandler,
    OctoponWebApiCronForm,
    build_web_api_properties,
)
from rich import print as rich_print

LOGGER = logging.getLogger(__name__)


async def main() -> None:
    """Take over what people changed at Google, and stop."""
    global_properties = build_global_properties()
    service_properties = build_web_api_properties()

    telemetry = LocalTelemetry()
    telemetry.prepare()

    realm_codec_registry = ModuleExplorerRealmCodecRegistry.build_from_module_root(
        octopon.core
    )
    concept_registry = ModuleExplorerConceptRegistry.build_from_module_root(
        octopon.core
    )
    cron_run_time_provider = CronRunTimeProvider()

    postgres_connection = PostgresConnection(
        PostgresConnection.Config(
            service_properties.postgres_db_url,
            service_properties.alembic_ini_path,
            service_properties.alembic_migrations_path,
        ),
    )

    mutation_invocation_storage_engine = PostgresMutationInvocationStorageEngine(
        realm_codec_registry, postgres_connection
    )

    invocation_recorder = PersistentMutationInvocationRecorder(
        storage_engine=mutation_invocation_storage_engine,
    )

    domain_storage_engine = PostgresDomainStorageEngine.build_from_module_root(
        realm_codec_registry, postgres_connection, octopon.core
    )

    database_check = PostgresDatabaseCheck(postgres_connection)

    # Nobody is told.
    email_sender = NoOpEmailSender(env=global_properties.env)
    notification_sender = NoOpNotificationSender()

    google_oauth_client = GoogleOauthClient(
        client_id=service_properties.google_client_id,
        client_secret=service_properties.google_client_secret,
        refresh_token_encryption_key=(
            service_properties.google_refresh_token_encryption_key
        ),
    )

    ports = OctoponPorts(
        domain_storage_engine=domain_storage_engine,
        database_check=database_check,
        email_sender=email_sender,
        notification_sender=notification_sender,
        google_oauth_client=google_oauth_client,
    )

    cron_app_form = OctoponWebApiCronForm.build_from_module_root(
        ports,
        global_properties,
        service_properties,
        cron_run_time_provider,
        realm_codec_registry,
        concept_registry,
        invocation_recorder,
        SyncGoogleUserDataDoAllUseCase,
        OctoponExceptionHandler,
        service_properties.execution_mode,
        octopon.webapi_sync_google_user_data_do_all.config,
    )

    rich_print("=" * 80)
    rich_print(
        f"Starting {global_properties.public_name} WebAPI cron (Sync Google user data):"
    )
    rich_print(f"  Version: {global_properties.version}")
    rich_print(f"  Universe: {global_properties.universe}")
    rich_print(f"  Environment: {global_properties.env}")
    rich_print(f"  Instance: {global_properties.instance}")
    rich_print(f"  Auth Provider: {global_properties.auth_provider}")
    rich_print(f"  Execution Mode: {service_properties.execution_mode.value}")
    rich_print("-" * 80)
    rich_print("Component Classes:")
    rich_print(f"  Telemetry: {telemetry.__class__.__name__}")
    rich_print(
        "  Mutation Invocation Storage Engine: "
        f"{mutation_invocation_storage_engine.__class__.__name__}"
    )
    rich_print(f"  Invocation Recorder: {invocation_recorder.__class__.__name__}")
    rich_print(f"  Domain Storage Engine: {domain_storage_engine.__class__.__name__}")
    rich_print(f"  Database Check: {database_check.__class__.__name__}")
    rich_print(f"  Email Sender: {email_sender.__class__.__name__}")
    rich_print(f"  Notification Sender: {notification_sender.__class__.__name__}")
    rich_print(f"  Google OAuth Client: {google_oauth_client.__class__.__name__}")
    rich_print("=" * 80)

    try:
        await cron_app_form.run(sys.argv)
    finally:
        await postgres_connection.dispose()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        LOGGER.info("Stopped")
