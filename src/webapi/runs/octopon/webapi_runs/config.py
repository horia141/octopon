"""How the program that looks after the runs of agents is set up."""

import enum
import os
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from jupiter.framework.service_properties import ServiceProperties
from jupiter.framework.sqlalchemy_async_url import normalized_async_sqlalchemy_db_url
from jupiter.framework.utils.find_up_the_dir_tree import find_up_the_dir_tree
from octopon.core.backend_blend import OctoponAgentBackend
from octopon.core.config import load_config_project_env


class OctoponAgentHost(enum.Enum):
    """Where the workers of runs are."""

    # Nothing keeps those from anything that this program can do.
    PROCESS = "process"
    DOCKER = "docker"


@dataclass(frozen=True)
class OctoponWebApiProperties(ServiceProperties):
    """Properties of the program that looks after the runs of agents."""

    postgres_db_url: str
    redis_url: str
    # Where workers run.
    agent_host: OctoponAgentHost
    # Where workers find Redis, which lets each of them in to its own run only.
    agent_redis_url: str
    # Their image, and the volume with the sockets that they can get to, if they are containers.
    agent_image: str
    agent_sockets_volume: str
    # What Claude needs, if that is the agent.
    agent_model: str
    anthropic_api_key: str
    # What sends notifications, as in the server.
    web_push_private_key: str
    web_push_contact_url: str
    apple_team_id: str
    apple_push_key_id: str
    apple_push_private_key: str
    apple_app_id: str
    firebase_service_account: str
    alembic_ini_path: Path
    alembic_migrations_path: Path
    # The folder with the sources of apps.
    app_sources_path: Path
    # The folder with what happened in runs.
    runs_path: Path
    # How many agents work at once.
    most_runs_at_once: int

    def worker_environment(self, agent: OctoponAgentBackend) -> dict[str, str]:
        """What workers get to know. It is only what they need, as an agent can read all of it."""
        environment = {"AGENT": agent.value, "REDIS_URL": self.agent_redis_url}
        if agent != OctoponAgentBackend.CLAUDE:
            return environment
        if self.agent_host == OctoponAgentHost.PROCESS:
            raise Exception(
                "Claude only works in a container: set AGENT_HOST to docker"
            )
        if self.anthropic_api_key in ("", "FAKEFAKE"):
            raise Exception(
                "Claude needs a key: put ANTHROPIC_API_KEY in Config.project.secret"
            )
        return {
            **environment,
            "AGENT_MODEL": self.agent_model,
            "ANTHROPIC_API_KEY": self.anthropic_api_key,
        }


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
    agent_host = OctoponAgentHost(os.getenv("AGENT_HOST"))
    agent_redis_url = cast(str, os.getenv("AGENT_REDIS_URL"))
    agent_image = cast(str, os.getenv("AGENT_IMAGE"))
    agent_sockets_volume = cast(str, os.getenv("AGENT_SOCKETS_VOLUME"))
    agent_model = cast(str, os.getenv("AGENT_MODEL"))
    anthropic_api_key = cast(str, os.getenv("ANTHROPIC_API_KEY"))
    web_push_private_key = cast(str, os.getenv("WEB_PUSH_PRIVATE_KEY"))
    web_push_contact_url = cast(str, os.getenv("HOSTED_GLOBAL_WEBUI_URL"))
    apple_team_id = cast(str, os.getenv("APPLE_TEAM_ID"))
    apple_push_key_id = cast(str, os.getenv("APPLE_PUSH_KEY_ID"))
    apple_push_private_key = cast(str, os.getenv("APPLE_PUSH_PRIVATE_KEY"))
    apple_app_id = cast(str, os.getenv("BUNDLE_ID"))
    firebase_service_account = cast(str, os.getenv("FIREBASE_SERVICE_ACCOUNT"))
    alembic_ini_path = Path(cast(str, os.getenv("ALEMBIC_INI_PATH")))
    alembic_migrations_path = Path(cast(str, os.getenv("ALEMBIC_MIGRATIONS_PATH")))
    app_sources_path = Path(cast(str, os.getenv("APP_SOURCES_PATH")))
    runs_path = Path(cast(str, os.getenv("RUNS_PATH")))
    most_runs_at_once = int(cast(str, os.getenv("MOST_RUNS_AT_ONCE")))

    if not alembic_ini_path.is_absolute():
        alembic_ini_path = find_up_the_dir_tree(Path(__file__).parent, alembic_ini_path)
    if not alembic_migrations_path.is_absolute():
        alembic_migrations_path = find_up_the_dir_tree(
            Path(__file__).parent, alembic_migrations_path
        )
    # They are made by who needs them first, so they may not be there yet.
    if not app_sources_path.is_absolute():
        app_sources_path = (service_config_path.parent / app_sources_path).resolve()
    if not runs_path.is_absolute():
        runs_path = (service_config_path.parent / runs_path).resolve()

    return OctoponWebApiProperties(
        postgres_db_url=postgres_db_url,
        redis_url=redis_url,
        agent_host=agent_host,
        agent_redis_url=agent_redis_url,
        agent_image=agent_image,
        agent_sockets_volume=agent_sockets_volume,
        agent_model=agent_model,
        anthropic_api_key=anthropic_api_key,
        web_push_private_key=web_push_private_key,
        web_push_contact_url=web_push_contact_url,
        apple_team_id=apple_team_id,
        apple_push_key_id=apple_push_key_id,
        apple_push_private_key=apple_push_private_key,
        apple_app_id=apple_app_id,
        firebase_service_account=firebase_service_account,
        alembic_ini_path=alembic_ini_path,
        alembic_migrations_path=alembic_migrations_path,
        app_sources_path=app_sources_path,
        runs_path=runs_path,
        most_runs_at_once=most_runs_at_once,
    )
