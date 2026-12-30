"""How ThoughtForge configures the framework: what every program and use case is built with."""

import abc
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Generic, TypeVar

import dotenv
from jupiter.framework.auth.auth_token import AuthToken
from jupiter.framework.component_properties import ComponentProperties
from jupiter.framework.global_properties import GlobalProperties
from jupiter.framework.ports import DomainPorts
from jupiter.framework.sqlalchemy_async_url import normalized_async_sqlalchemy_db_url
from jupiter.framework.storage.postgres.connection import PostgresConnection
from jupiter.framework.use_case import (
    GuestReadonlyContext,
    GuestReadonlyUseCase,
    GuestSession,
)
from jupiter.framework.use_case_io import UseCaseArgsBase, UseCaseResultBase
from jupiter.framework.utils.find_up_the_dir_tree import find_up_the_dir_tree
from jupiter.framework.value import EnumValue
from octopon.core.env import Env
from octopon.core.health.database_check import DatabaseCheck
from octopon.core.instance import Instance
from octopon.core.universe import Universe

_MIGRATIONS: Final[Path] = Path(__file__).resolve().parents[2] / "migrations"

_ArgsT = TypeVar("_ArgsT", bound=UseCaseArgsBase)
_ResultT = TypeVar("_ResultT", bound=UseCaseResultBase | None)


@dataclass(frozen=True)
class OctoponPorts(DomainPorts):
    """What the use cases reach the world through."""

    database_check: DatabaseCheck


@dataclass(frozen=True)
class OctoponGlobalProperties(GlobalProperties):
    """What every program knows about the copy of ThoughtForge it is a part of."""

    public_name: str
    description: str
    universe: Universe
    env: Env
    instance: Instance
    version: str

    def allows(
        self, only_for: list[EnumValue] | None, excluded: list[EnumValue] | None
    ) -> bool:
        """Whether something that is only for some environments is there in this one."""
        return (only_for is None or self.env in only_for) and (
            excluded is None or self.env not in excluded
        )


@dataclass(frozen=True)
class OctoponComponentProperties(ComponentProperties):
    """The program that something was asked through, such as the web API."""

    component: str
    version: str

    def allows(
        self, only_for: list[EnumValue] | None, excluded: list[EnumValue] | None
    ) -> bool:
        """Every program can do everything, as nothing tells them apart yet."""
        return True

    def as_event_source(self) -> str:
        """How it is called in the history of what it changed."""
        return f"{self.component}@{self.version}"


def load_config_files(package: Path) -> None:
    """Read the config files of the program in a folder, or in one above it.

    What is set already wins over `Config.global` and `Config.project`, which is how a task or a
    deployment gives its own. `Config.project.secret` wins over everything, and need not be there.
    """
    project = find_up_the_dir_tree(package, "Config.project")
    dotenv.load_dotenv(find_up_the_dir_tree(package, "Config.global"))
    dotenv.load_dotenv(project)
    secret = project.with_name("Config.project.secret")
    if secret.exists():
        dotenv.load_dotenv(secret, override=True)


def required_variable(name: str) -> str:
    """An environment variable that has to be there, and have something in it."""
    value = os.environ.get(name, "")
    if value == "":
        raise ValueError(f"{name} is not set")
    return value


def build_global_properties() -> OctoponGlobalProperties:
    """What the environment says, once the config files are read into it."""
    return OctoponGlobalProperties(
        public_name=required_variable("PUBLIC_NAME"),
        description=required_variable("DESCRIPTION"),
        universe=Universe(required_variable("UNIVERSE")),
        env=Env(required_variable("ENV")),
        instance=Instance(required_variable("INSTANCE")),
        version=required_variable("VERSION"),
    )


def build_postgres_connection(url: str) -> PostgresConnection:
    """A connection to the database at a URL. Preparing it applies our migrations."""
    return PostgresConnection(
        PostgresConnection.Config(
            postgres_db_url=normalized_async_sqlalchemy_db_url(
                url, async_engine_scheme="postgresql+asyncpg", label="Postgres"
            ),
            alembic_ini_path=_MIGRATIONS / "alembic.ini",
            alembic_migrations_path=_MIGRATIONS,
        )
    )


class OctoponGuestReadonlyUseCase(
    GuestReadonlyUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponComponentProperties,
        GuestSession,
        GuestReadonlyContext,
        _ArgsT,
        _ResultT,
    ],
    abc.ABC,
    Generic[_ArgsT, _ResultT],
):
    """A use case that changes nothing, for anybody, signed in or not."""

    async def _construct_context(
        self, auth_token: AuthToken | None
    ) -> GuestReadonlyContext:
        """Who asks, if they are signed in."""
        return GuestReadonlyContext(auth_token)
