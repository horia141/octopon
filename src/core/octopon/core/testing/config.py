"""What tests configure ThoughtForge with."""

import dataclasses
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.base.trace_id import TraceId
from jupiter.framework.context import DomainContext
from jupiter.framework.sqlalchemy_async_url import normalized_async_sqlalchemy_db_url
from jupiter.framework.storage.postgres.connection import PostgresConnection
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from octopon.core.app import (
    AppCore,
    AppDistribution,
    AppPlatform,
    AppShell,
    AppVersion,
)
from octopon.core.backend_blend import (
    OctoponAgentBackend,
    OctoponAuthProvider,
    OctoponEmailVerificationStrategy,
    OctoponNotificationsBackend,
)
from octopon.core.config import OctoponComponentProperties, OctoponGlobalProperties
from octopon.core.env import Env
from octopon.core.health.database_check import DatabaseCheck
from octopon.core.instance import Instance
from octopon.core.universe import Universe

_MIGRATIONS = Path(__file__).resolve().parents[3] / "migrations"


@dataclass(frozen=True)
class FakeDatabaseCheck(DatabaseCheck):
    """Says what it is told to."""

    does_work: bool

    async def works(self) -> bool:
        """What the test says."""
        return self.does_work


def make_global_properties(**overrides: Any) -> OctoponGlobalProperties:
    """Those of a developer's machine. Pass any field to change it, as in `env=...`."""
    properties = OctoponGlobalProperties(
        public_name="ThoughtForge",
        description="A tool",
        universe=Universe("dev"),
        env=Env.LOCAL,
        instance=Instance("test"),
        version=AppVersion("1.2.3"),
        auth_provider=OctoponAuthProvider.LOCAL,
        email_verification_strategy=OctoponEmailVerificationStrategy.NONE,
        notifications_backend=OctoponNotificationsBackend.NOOP,
        agent_backend=OctoponAgentBackend.PRETEND,
        quick_edit_cost_limit_usd=5.0,
    )
    return dataclasses.replace(properties, **overrides)


def make_component_properties(
    core: AppCore = AppCore.WEBUI,
) -> OctoponComponentProperties:
    """The web app, in a browser."""
    return OctoponComponentProperties.for_app(
        core=core,
        the_shell=AppShell.BROWSER,
        platform=AppPlatform.DESKTOP_MACOS,
        distribution=AppDistribution.WEB,
        version=AppVersion("1.2.3"),
    )


def make_domain_context(
    at: Timestamp = DEFAULT_TEST_TIME, context_str: str = "user:1"
) -> DomainContext:
    """What an entity is made or changed with, by a user."""
    ctx = DomainContext.build_with_no_context_str(
        make_component_properties(), TraceId.new(), at
    )
    ctx._set_context_str(context_str)
    return ctx


def make_postgres_connection(url: str) -> PostgresConnection:
    """A connection to this database, with the migrations of the core."""
    return PostgresConnection(
        PostgresConnection.Config(
            normalized_async_sqlalchemy_db_url(
                url, async_engine_scheme="postgresql+asyncpg", label="Postgres"
            ),
            _MIGRATIONS / "alembic.ini",
            _MIGRATIONS,
        )
    )
