"""The program that looks after the runs of agents."""

# Wiring: builds the program from its config, and runs it until it is told to stop.

import asyncio
import logging
import os
import signal
import sys
from typing import Final

import octopon.core
from jupiter.framework import run as framework_run
from jupiter.framework.mutation_inovcation.recorders.impl.postgres import (
    PostgresMutationInvocationStorageEngine,
)
from jupiter.framework.mutation_inovcation.recorders.persistent import (
    PersistentMutationInvocationRecorder,
)
from jupiter.framework.object_store.impl.folder import FolderObjectStore
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.run.agent_use_case import find_agent_use_cases
from jupiter.framework.run.bus.impl.redis import RedisRunBus
from jupiter.framework.run.keeper.host.host import RunHost
from jupiter.framework.run.keeper.host.impl.docker import DockerRunHost
from jupiter.framework.run.keeper.host.impl.process import ProcessRunHost
from jupiter.framework.run.keeper.keeper import RunKeeper
from jupiter.framework.run.service.record import RecordRunService
from jupiter.framework.storage.postgres.connection import PostgresConnection
from jupiter.framework.storage.postgres.storage_engine import (
    PostgresDomainStorageEngine,
)
from jupiter.framework.telemetry.local.local import LocalTelemetry
from jupiter.framework.time_provider import TimeProvider
from octopon.core.app import AppComponent
from octopon.core.apps.sub.source.impl.git import GitAppSource
from octopon.core.backend_blend import OctoponNotificationsBackend
from octopon.core.config import (
    OctoponComponentProperties,
    OctoponGlobalProperties,
    OctoponPorts,
    build_global_properties,
)
from octopon.core.env import Env
from octopon.core.health.impl.postgres_database_check import PostgresDatabaseCheck
from octopon.core.notifications.impl.noop import NoOpNotificationSender
from octopon.core.notifications.impl.push_notification_sender import (
    PushNotificationSender,
)
from octopon.core.notifications.notification_sender import NotificationSender
from octopon.core.users.sub.email_verification.impl.noop import NoOpEmailSender
from octopon.webapi_runs.config import (
    OctoponAgentHost,
    OctoponWebApiProperties,
    build_web_api_properties,
)
from redis.asyncio import Redis
from rich import print as rich_print

LOGGER = logging.getLogger(__name__)

WORKER: Final[str] = "octopon.agent_worker.main"


def _build_run_host(
    global_properties: OctoponGlobalProperties,
    service_properties: OctoponWebApiProperties,
) -> RunHost:
    """Build where workers run."""
    environment = service_properties.worker_environment(global_properties.agent_backend)
    match service_properties.agent_host:
        case OctoponAgentHost.PROCESS:
            return ProcessRunHost(
                [sys.executable, "-m", WORKER],
                # The path is where its git is.
                {**environment, "PATH": os.environ["PATH"]},
            )
        case OctoponAgentHost.DOCKER:
            return DockerRunHost(
                service_properties.agent_image,
                ["/opt/octopon/venv/bin/python", "-m", WORKER],
                environment,
                sockets_volume=service_properties.agent_sockets_volume,
                name_prefix=f"octopon-{global_properties.instance}",
            )


async def main() -> None:
    """Look after them, until this is told to stop."""
    global_properties = build_global_properties()
    service_properties = build_web_api_properties()

    telemetry = LocalTelemetry()
    telemetry.prepare()

    realm_codec_registry = ModuleExplorerRealmCodecRegistry.build_from_module_root(
        octopon.core, framework_run
    )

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
        realm_codec_registry, postgres_connection, octopon.core, framework_run
    )

    database_check = PostgresDatabaseCheck(postgres_connection)

    time_provider = TimeProvider()

    # Nobody gets an email about what an agent does.
    email_sender = NoOpEmailSender(env=global_properties.env)

    notification_sender: NotificationSender
    if global_properties.notifications_backend == OctoponNotificationsBackend.PUSH:
        notification_sender = PushNotificationSender.with_keys(
            time_provider,
            web_push_private_key=service_properties.web_push_private_key,
            web_push_contact_url=service_properties.web_push_contact_url,
            apple_team_id=service_properties.apple_team_id,
            apple_push_key_id=service_properties.apple_push_key_id,
            apple_push_private_key=service_properties.apple_push_private_key,
            apple_app_id=service_properties.apple_app_id,
            # Where the apps are that somebody starts from Xcode.
            is_apple_sandbox=global_properties.env == Env.LOCAL,
            firebase_service_account=service_properties.firebase_service_account,
        )
    else:
        notification_sender = NoOpNotificationSender()

    app_source = GitAppSource(
        service_properties.app_sources_path, author=global_properties.public_name
    )
    await app_source.prepare()

    redis = Redis.from_url(service_properties.redis_url)
    run_bus = RedisRunBus(realm_codec_registry, redis)
    object_store = FolderObjectStore(service_properties.runs_path)

    ports = OctoponPorts(
        domain_storage_engine=domain_storage_engine,
        database_check=database_check,
        email_sender=email_sender,
        notification_sender=notification_sender,
        app_source=app_source,
        run_bus=run_bus,
        object_store=object_store,
    )

    agent_use_cases = find_agent_use_cases(octopon.core)
    run_host = _build_run_host(global_properties, service_properties)
    run_keeper = RunKeeper(
        ports,
        realm_codec_registry,
        agent_use_cases,
        RecordRunService(
            ports, realm_codec_registry, agent_use_cases, invocation_recorder
        ),
        run_host,
        time_provider,
        OctoponComponentProperties.for_cron(
            AppComponent("Runs"), global_properties.version
        ),
        most_at_work=service_properties.most_runs_at_once,
    )

    rich_print("=" * 80)
    rich_print(f"Starting {global_properties.public_name} WebAPI runs:")
    rich_print(f"  Version: {global_properties.version}")
    rich_print(f"  Universe: {global_properties.universe}")
    rich_print(f"  Environment: {global_properties.env}")
    rich_print(f"  Instance: {global_properties.instance}")
    rich_print(f"  Agent: {global_properties.agent_backend}")
    rich_print(f"  Agent Model: {service_properties.agent_model}")
    rich_print(f"  Agent Host: {service_properties.agent_host}")
    rich_print(f"  Most Runs At Once: {service_properties.most_runs_at_once}")
    rich_print(f"  Agent Use Cases: {', '.join(agent_use_cases) or 'none'}")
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
    rich_print(
        "  Notification Channels: "
        f"{', '.join(it.value for it in notification_sender.channels) or 'none'}"
    )
    rich_print(f"  App Source: {app_source.__class__.__name__}")
    rich_print(f"  Run Bus: {run_bus.__class__.__name__}")
    rich_print(f"  Object Store: {object_store.__class__.__name__}")
    rich_print(f"  Run Host: {run_host.__class__.__name__}")
    rich_print("=" * 80)

    # The other way to stop it is already an interrupt.
    keeping = asyncio.create_task(run_keeper.run())
    asyncio.get_running_loop().add_signal_handler(signal.SIGTERM, keeping.cancel)
    try:
        await keeping
    except asyncio.CancelledError:
        LOGGER.info("Stopped")
    finally:
        await redis.aclose()
        await postgres_connection.dispose()


def run() -> None:
    """Run it, which is also what starts it again when its code changes."""
    asyncio.run(main())


if __name__ == "__main__":
    run()
