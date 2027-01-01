"""How the program that checks that Apple still knows those who sign in with it configures the framework."""

import abc
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Generic, TypeVar, cast

from jupiter.framework.appform.cron.appform import Cron
from jupiter.framework.appform.cron.exception import CronExceptionHandler
from jupiter.framework.appform.cron.execution_mode import CronExecutionMode
from jupiter.framework.service_properties import ServiceProperties
from jupiter.framework.sqlalchemy_async_url import normalized_async_sqlalchemy_db_url
from jupiter.framework.utils.find_up_the_dir_tree import find_up_the_dir_tree
from octopon.core.config import (
    OctoponComponentProperties,
    OctoponGlobalProperties,
    OctoponPorts,
    load_config_project_env,
)

_ExceptionT = TypeVar("_ExceptionT", bound=Exception)


@dataclass(frozen=True)
class OctoponWebApiProperties(ServiceProperties):
    """Properties of a ThoughtForge WebAPI cron process."""

    execution_mode: CronExecutionMode
    postgres_db_url: str
    alembic_ini_path: Path
    alembic_migrations_path: Path
    apple_team_id: str
    apple_key_id: str
    apple_services_id: str
    apple_native_client_id: str
    apple_private_key: str
    apple_refresh_token_encryption_key: str


def build_web_api_properties() -> OctoponWebApiProperties:
    """Build the cron properties from the environment."""
    service_config_path = find_up_the_dir_tree(Path(__file__).parent, "Config.project")
    load_config_project_env(service_config_path)

    execution_mode = CronExecutionMode(
        cast(str, os.getenv("WEBAPI_CRON_EXECUTION_MODE"))
    )
    postgres_db_url = normalized_async_sqlalchemy_db_url(
        os.getenv("POSTGRES_DB_URL"),
        async_engine_scheme="postgresql+asyncpg",
        label="Postgres",
    )
    alembic_ini_path = Path(cast(str, os.getenv("ALEMBIC_INI_PATH")))
    alembic_migrations_path = Path(cast(str, os.getenv("ALEMBIC_MIGRATIONS_PATH")))

    apple_team_id = cast(str, os.getenv("APPLE_TEAM_ID"))
    apple_key_id = cast(str, os.getenv("APPLE_KEY_ID"))
    apple_services_id = cast(str, os.getenv("APPLE_SERVICES_ID"))
    # The mobile app signs in with Apple as itself.
    apple_native_client_id = cast(str, os.getenv("BUNDLE_ID"))
    apple_private_key = cast(str, os.getenv("APPLE_PRIVATE_KEY"))
    apple_refresh_token_encryption_key = cast(
        str, os.getenv("APPLE_REFRESH_TOKEN_ENCRYPTION_KEY")
    )

    if not alembic_ini_path.is_absolute():
        alembic_ini_path = find_up_the_dir_tree(Path(__file__).parent, alembic_ini_path)
    if not alembic_migrations_path.is_absolute():
        alembic_migrations_path = find_up_the_dir_tree(
            Path(__file__).parent, alembic_migrations_path
        )

    return OctoponWebApiProperties(
        execution_mode=execution_mode,
        postgres_db_url=postgres_db_url,
        alembic_ini_path=alembic_ini_path,
        alembic_migrations_path=alembic_migrations_path,
        apple_team_id=apple_team_id,
        apple_key_id=apple_key_id,
        apple_services_id=apple_services_id,
        apple_native_client_id=apple_native_client_id,
        apple_private_key=apple_private_key,
        apple_refresh_token_encryption_key=apple_refresh_token_encryption_key,
    )


class OctoponExceptionHandler(
    CronExceptionHandler[OctoponGlobalProperties, OctoponWebApiProperties, _ExceptionT],
    abc.ABC,
    Generic[_ExceptionT],
):
    """A ThoughtForge cron exception handler."""


class OctoponWebApiCronForm(
    Cron[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponWebApiProperties,
        OctoponComponentProperties,
    ]
):
    """A ThoughtForge WebAPI cron app form."""
