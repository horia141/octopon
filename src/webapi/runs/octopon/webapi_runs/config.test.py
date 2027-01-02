"""Tests for how the program that looks after the runs of agents is set up."""

import os
from pathlib import Path

import pytest
from octopon.webapi_runs.config import build_web_api_properties


@pytest.fixture(autouse=True)
def _clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """An environment that is thrown away, with nothing of the config in it."""
    monkeypatch.setattr(os, "environ", os.environ.copy())
    for name in (
        *("POSTGRES_DB_URL", "REDIS_URL", "RUNS_PATH", "MOST_RUNS_AT_ONCE"),
        *("ALEMBIC_INI_PATH", "ALEMBIC_MIGRATIONS_PATH", "APP_SOURCES_PATH"),
    ):
        os.environ.pop(name, None)


def test_the_properties_are_what_the_config_says() -> None:
    """It uses the database, the Redis and the files of the server."""
    properties = build_web_api_properties()
    assert properties.postgres_db_url.startswith("postgresql+asyncpg://octopon:")
    assert properties.redis_url == "redis://127.0.0.1:8106"
    assert properties.alembic_ini_path.is_file()
    assert (properties.alembic_migrations_path / "versions").is_dir()
    assert properties.most_runs_at_once == 3
    # Where run:srv puts it, for the instance dev.
    instance = (
        properties.alembic_migrations_path.resolve().parents[2] / ".build-cache/run/dev"
    )
    assert properties.app_sources_path == instance / "appsources"
    assert properties.runs_path == instance / "runs"


def test_an_instance_can_say_otherwise() -> None:
    """As in an image, where a full path says where things are."""
    os.environ["ALEMBIC_INI_PATH"] = "/migrations/alembic.ini"
    os.environ["ALEMBIC_MIGRATIONS_PATH"] = "/migrations"
    os.environ["APP_SOURCES_PATH"] = "/appsources"
    os.environ["RUNS_PATH"] = "/runs"
    os.environ["MOST_RUNS_AT_ONCE"] = "10"
    properties = build_web_api_properties()
    assert properties.alembic_ini_path == Path("/migrations/alembic.ini")
    assert properties.alembic_migrations_path == Path("/migrations")
    assert properties.app_sources_path == Path("/appsources")
    assert properties.runs_path == Path("/runs")
    assert properties.most_runs_at_once == 10
