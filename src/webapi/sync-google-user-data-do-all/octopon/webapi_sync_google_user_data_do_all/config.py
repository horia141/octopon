"""How the program that takes over what people changed at Google configures the framework."""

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
    google_client_id: str
    google_client_secret: str
    google_refresh_token_encryption_key: str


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

    google_client_id = cast(str, os.getenv("GOOGLE_CLIENT_ID"))
    google_client_secret = cast(str, os.getenv("GOOGLE_CLIENT_SECRET"))
    google_refresh_token_encryption_key = cast(
        str, os.getenv("GOOGLE_REFRESH_TOKEN_ENCRYPTION_KEY")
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
        google_client_id=google_client_id,
        google_client_secret=google_client_secret,
        google_refresh_token_encryption_key=google_refresh_token_encryption_key,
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
