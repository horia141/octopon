"""How the program that finishes apps configures the framework."""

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
    # The folder with the repositories of the apps.
    app_sources_path: Path
    # The folder with what they are made from.
    templates_path: Path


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
    app_sources_path = Path(cast(str, os.getenv("APP_SOURCES_PATH")))
    templates_path = Path(cast(str, os.getenv("TEMPLATES_PATH")))

    if not alembic_ini_path.is_absolute():
        alembic_ini_path = find_up_the_dir_tree(Path(__file__).parent, alembic_ini_path)
    if not alembic_migrations_path.is_absolute():
        alembic_migrations_path = find_up_the_dir_tree(
            Path(__file__).parent, alembic_migrations_path
        )
    if not templates_path.is_absolute():
        templates_path = find_up_the_dir_tree(Path(__file__).parent, templates_path)
    # It is made by who needs it first, so it may not be there yet.
    if not app_sources_path.is_absolute():
        app_sources_path = (service_config_path.parent / app_sources_path).resolve()

    return OctoponWebApiProperties(
        execution_mode=execution_mode,
        postgres_db_url=postgres_db_url,
        alembic_ini_path=alembic_ini_path,
        alembic_migrations_path=alembic_migrations_path,
        app_sources_path=app_sources_path,
        templates_path=templates_path,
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
