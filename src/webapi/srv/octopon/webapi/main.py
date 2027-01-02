"""The server."""

# Wiring: builds the server from its config, migrates the database, and serves it.

import argparse
import asyncio
import json
import logging
import sys
from pathlib import Path

import octopon.core
import octopon.webapi.config
import octopon.webapi.exceptions
from jupiter.framework import run as framework_run
from jupiter.framework.auth.auth_token_stamper import AuthTokenStamper
from jupiter.framework.concepts.standard import ModuleExplorerConceptRegistry
from jupiter.framework.mutation_inovcation.recorders.impl.postgres import (
    PostgresMutationInvocationStorageEngine,
)
from jupiter.framework.mutation_inovcation.recorders.persistent import (
    PersistentMutationInvocationRecorder,
)
from jupiter.framework.object_store.impl.folder import FolderObjectStore
from jupiter.framework.progress_reporter.reporters.websocket import (
    WebsocketProgressReporterFactory,
)
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.run.bus.impl.redis import RedisRunBus
from jupiter.framework.storage.postgres.connection import PostgresConnection
from jupiter.framework.storage.postgres.storage_engine import (
    PostgresDomainStorageEngine,
)
from jupiter.framework.telemetry.local.local import LocalTelemetry
from jupiter.framework.time_provider import PerRequestTimeProvider
from octopon.core.apps.sub.source.impl.git import GitAppSource
from octopon.core.apps.sub.template.templates import AppTemplates
from octopon.core.backend_blend import (
    OctoponNotificationsBackend,
    OctoponWebApiEmailSender,
)
from octopon.core.config import OctoponPorts, build_global_properties
from octopon.core.env import Env
from octopon.core.health.impl.postgres_database_check import PostgresDatabaseCheck
from octopon.core.notifications.impl.apple_push import ApplePush
from octopon.core.notifications.impl.apple_push_key import ApplePushKey
from octopon.core.notifications.impl.firebase_account import FirebaseAccount
from octopon.core.notifications.impl.firebase_push import FirebasePush
from octopon.core.notifications.impl.noop import NoOpNotificationSender
from octopon.core.notifications.impl.push_notification_sender import (
    PushNotificationSender,
)
from octopon.core.notifications.impl.web_push import WebPush
from octopon.core.notifications.impl.web_push_key import WebPushKey
from octopon.core.notifications.notification_sender import NotificationSender
from octopon.core.users.sub.auth_apple.oauth_client import AppleOauthClient
from octopon.core.users.sub.auth_google.oauth_client import GoogleOauthClient
from octopon.core.users.sub.email_verification.email_sender import EmailSender
from octopon.core.users.sub.email_verification.impl.noop import NoOpEmailSender
from octopon.core.users.sub.email_verification.impl.resend import ResendEmailSender
from octopon.webapi.config import OctoponWebApiAppForm, build_web_api_properties
from redis.asyncio import Redis
from rich import print as rich_print

LOGGER = logging.getLogger(__name__)


def main(only_migrate: bool = False, only_describe: Path | None = None) -> None:
    """Run the server until it is told to stop, or do only what it is asked to."""
    # Load configuration
    global_properties = build_global_properties()
    service_properties = build_web_api_properties(global_properties)

    telemetry = LocalTelemetry()
    telemetry.prepare()

    # Basic infrastructure
    realm_codec_registry = ModuleExplorerRealmCodecRegistry.build_from_module_root(
        octopon.core, framework_run
    )
    concept_registry = ModuleExplorerConceptRegistry.build_from_module_root(
        octopon.core
    )
    request_time_provider = PerRequestTimeProvider()

    auth_token_stamper = AuthTokenStamper(
        auth_token_secret=service_properties.auth_token_secret,
        time_provider=request_time_provider,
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

    progress_reporter_factory = WebsocketProgressReporterFactory()

    # Domain ports
    domain_storage_engine = PostgresDomainStorageEngine.build_from_module_root(
        realm_codec_registry, postgres_connection, octopon.core, framework_run
    )

    database_check = PostgresDatabaseCheck(postgres_connection)

    email_sender: EmailSender
    if service_properties.email_sender_backend == OctoponWebApiEmailSender.RESEND:
        email_sender = ResendEmailSender(
            api_key=service_properties.resend_api_key,
            from_email=service_properties.resend_from_email,
            public_name=global_properties.public_name,
        )
    else:
        email_sender = NoOpEmailSender(env=global_properties.env)

    google_oauth_client = GoogleOauthClient(
        client_id=service_properties.google_client_id,
        client_secret=service_properties.google_client_secret,
        refresh_token_encryption_key=(
            service_properties.google_refresh_token_encryption_key
        ),
    )

    apple_oauth_client = AppleOauthClient(
        team_id=service_properties.apple_team_id,
        key_id=service_properties.apple_key_id,
        services_id=service_properties.apple_services_id,
        native_client_id=service_properties.apple_native_client_id,
        private_key=service_properties.apple_private_key,
        refresh_token_encryption_key=(
            service_properties.apple_refresh_token_encryption_key
        ),
    )

    notification_sender: NotificationSender
    if global_properties.notifications_backend == OctoponNotificationsBackend.PUSH:
        web_push = None
        if service_properties.web_push_private_key is not None:
            web_push = WebPush(
                WebPushKey.from_base64url(service_properties.web_push_private_key),
                service_properties.web_push_contact_url,
                request_time_provider,
            )
        apple_push = None
        if (
            service_properties.apple_push_key_id is not None
            and service_properties.apple_push_private_key is not None
        ):
            apple_push = ApplePush(
                ApplePushKey.from_pem(
                    service_properties.apple_team_id,
                    service_properties.apple_push_key_id,
                    service_properties.apple_push_private_key,
                ),
                service_properties.apple_native_client_id,
                request_time_provider,
                # Where the apps are that somebody starts from Xcode.
                is_sandbox=global_properties.env == Env.LOCAL,
            )
        firebase_push = None
        if service_properties.firebase_service_account is not None:
            firebase_push = FirebasePush(
                FirebaseAccount.from_json(service_properties.firebase_service_account),
                request_time_provider,
            )
        notification_sender = PushNotificationSender(
            web_push, apple_push, firebase_push
        )
    else:
        notification_sender = NoOpNotificationSender()

    app_source = GitAppSource(
        service_properties.app_sources_path, author=global_properties.public_name
    )
    app_templates = AppTemplates(service_properties.templates_path)

    redis = Redis.from_url(service_properties.redis_url)
    run_bus = RedisRunBus(realm_codec_registry, redis)
    object_store = FolderObjectStore(service_properties.runs_path)

    ports = OctoponPorts(
        domain_storage_engine=domain_storage_engine,
        database_check=database_check,
        email_sender=email_sender,
        notification_sender=notification_sender,
        app_source=app_source,
        app_templates=app_templates,
        google_oauth_client=google_oauth_client,
        apple_oauth_client=apple_oauth_client,
        run_bus=run_bus,
        object_store=object_store,
    )

    # Build the app form
    web_app_form = OctoponWebApiAppForm.build_from_module_root(
        ports,
        global_properties,
        service_properties,
        request_time_provider,
        realm_codec_registry,
        concept_registry,
        invocation_recorder,
        progress_reporter_factory,
        auth_token_stamper,
        octopon.webapi.config,
        octopon.webapi.exceptions,
        octopon.core,
    )

    if only_describe:
        description = web_app_form.asgi_app().openapi()
        only_describe.write_text(json.dumps(description, indent=2))
        return

    with asyncio.Runner() as runner:
        try:
            runner.run(postgres_connection.prepare())
            if only_migrate:
                LOGGER.info("The database has every migration")
                return

            runner.run(app_source.prepare())

            rich_print("=" * 80)
            rich_print(f"Starting {global_properties.public_name} WebAPI:")
            rich_print(f"  Version: {global_properties.version}")
            rich_print(f"  Universe: {global_properties.universe}")
            rich_print(f"  Environment: {global_properties.env}")
            rich_print(f"  Instance: {global_properties.instance}")
            rich_print(f"  Auth Provider: {global_properties.auth_provider}")
            rich_print(
                "  Email Verification Strategy: "
                f"{global_properties.email_verification_strategy}"
            )
            rich_print(f"  Notifications: {global_properties.notifications_backend}")
            rich_print("-" * 80)
            rich_print("Component Classes:")
            rich_print(f"  Telemetry: {telemetry.__class__.__name__}")
            rich_print(
                "  Mutation Invocation Storage Engine: "
                f"{mutation_invocation_storage_engine.__class__.__name__}"
            )
            rich_print(
                f"  Invocation Recorder: {invocation_recorder.__class__.__name__}"
            )
            rich_print(
                "  Progress Reporter Factory: "
                f"{progress_reporter_factory.__class__.__name__}"
            )
            rich_print(
                f"  Domain Storage Engine: {domain_storage_engine.__class__.__name__}"
            )
            rich_print(f"  Database Check: {database_check.__class__.__name__}")
            rich_print(f"  Email Sender: {email_sender.__class__.__name__}")
            rich_print(
                f"  Notification Sender: {notification_sender.__class__.__name__}"
            )
            rich_print(
                "  Notification Channels: "
                f"{', '.join(it.value for it in notification_sender.channels) or 'none'}"
            )
            rich_print(f"  App Source: {app_source.__class__.__name__}")
            rich_print(f"  App Templates: {app_templates.__class__.__name__}")
            rich_print(
                f"  Google OAuth Client: {google_oauth_client.__class__.__name__}"
            )
            rich_print(f"  Apple OAuth Client: {apple_oauth_client.__class__.__name__}")
            rich_print(f"  Run Bus: {run_bus.__class__.__name__}")
            rich_print(f"  Object Store: {object_store.__class__.__name__}")
            rich_print("=" * 80)

            # Run the app form
            runner.run(web_app_form.run(sys.argv))
        except KeyboardInterrupt:
            LOGGER.info("Stopped")
        finally:
            # On its own, as what stops the server also cancels everything it still does.
            runner.run(redis.aclose())
            runner.run(postgres_connection.dispose())


if __name__ == "__main__":
    # Not in `main`, as what starts the server again when its code changes has arguments of its own.
    parser = argparse.ArgumentParser(description="The ThoughtForge WebAPI")
    parser.add_argument(
        "--only-migrate", action="store_true", help="only migrate the database"
    )
    parser.add_argument(
        "--only-describe",
        type=Path,
        metavar="FILE",
        help="only write the OpenAPI description, which needs no database",
    )
    main(**vars(parser.parse_args()))
