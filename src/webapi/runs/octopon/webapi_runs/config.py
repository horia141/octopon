"""How the program that looks after the runs of agents is set up."""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from jupiter.framework.service_properties import ServiceProperties
from jupiter.framework.sqlalchemy_async_url import normalized_async_sqlalchemy_db_url
from jupiter.framework.utils.find_up_the_dir_tree import find_up_the_dir_tree
from octopon.core.config import load_config_project_env


@dataclass(frozen=True)
class OctoponWebApiProperties(ServiceProperties):
    """Properties of the program that looks after the runs of agents."""

    postgres_db_url: str
    redis_url: str
    alembic_ini_path: Path
    alembic_migrations_path: Path
    # The folder with what happened in runs.
    runs_path: Path
    # How many agents work at once.
    most_runs_at_once: int


def build_web_api_properties() -> OctoponWebApiProperties:
    """Build the properties from the environment."""
    service_config_path = find_up_the_dir_tree(Path(__file__).parent, "Config.project")
    load_config_project_env(service_config_path)

    postgres_db_url = normalized_async_sqlalchemy_db_url(
        os.getenv("POSTGRES_DB_URL"),
        async_engine_scheme="postgresql+asyncpg",
        label="Postgres",
    )
    redis_url = cast(str, os.getenv("REDIS_URL"))
    alembic_ini_path = Path(cast(str, os.getenv("ALEMBIC_INI_PATH")))
    alembic_migrations_path = Path(cast(str, os.getenv("ALEMBIC_MIGRATIONS_PATH")))
    runs_path = Path(cast(str, os.getenv("RUNS_PATH")))
    most_runs_at_once = int(cast(str, os.getenv("MOST_RUNS_AT_ONCE")))

    if not alembic_ini_path.is_absolute():
        alembic_ini_path = find_up_the_dir_tree(Path(__file__).parent, alembic_ini_path)
    if not alembic_migrations_path.is_absolute():
        alembic_migrations_path = find_up_the_dir_tree(
            Path(__file__).parent, alembic_migrations_path
        )
    # It is made with the first file, so it may not be there yet.
    if not runs_path.is_absolute():
        runs_path = (service_config_path.parent / runs_path).resolve()

    return OctoponWebApiProperties(
        postgres_db_url=postgres_db_url,
        redis_url=redis_url,
        alembic_ini_path=alembic_ini_path,
        alembic_migrations_path=alembic_migrations_path,
        runs_path=runs_path,
        most_runs_at_once=most_runs_at_once,
    )
