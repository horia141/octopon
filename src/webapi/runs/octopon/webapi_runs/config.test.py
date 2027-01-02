"""Tests for how the program that looks after the runs of agents is set up."""

import os
from pathlib import Path

import pytest
from octopon.core.backend_blend import OctoponAgentBackend
from octopon.webapi_runs.config import OctoponAgentHost, build_web_api_properties


@pytest.fixture(autouse=True)
def _clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """An environment that is thrown away, with nothing of the config in it."""
    monkeypatch.setattr(os, "environ", os.environ.copy())
    for name in (
        *("POSTGRES_DB_URL", "REDIS_URL", "RUNS_PATH", "MOST_RUNS_AT_ONCE"),
        *("AGENT_HOST", "AGENT_REDIS_URL", "AGENT_IMAGE", "AGENT_SOCKETS_VOLUME"),
        *("AGENT_MODEL", "ANTHROPIC_API_KEY"),
        *("WEB_PUSH_PRIVATE_KEY", "APPLE_TEAM_ID", "FIREBASE_SERVICE_ACCOUNT"),
        *("APPLE_PUSH_KEY_ID", "APPLE_PUSH_PRIVATE_KEY"),
        *("ALEMBIC_INI_PATH", "ALEMBIC_MIGRATIONS_PATH", "APP_SOURCES_PATH"),
    ):
        os.environ.pop(name, None)


def test_the_properties_are_what_the_config_says() -> None:
    """It uses the database, the Redis and the files of the server."""
    properties = build_web_api_properties()
    assert properties.postgres_db_url.startswith("postgresql+asyncpg://octopon:")
    assert properties.redis_url == "redis://:FAKEFAKE@127.0.0.1:8106"
    assert properties.agent_host == OctoponAgentHost.PROCESS
    assert properties.agent_redis_url == "redis://127.0.0.1:8106"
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
    os.environ["AGENT_HOST"] = "docker"
    os.environ["AGENT_REDIS_URL"] = "unix:///sockets/redis.sock"
    os.environ["AGENT_IMAGE"] = "some-image"
    os.environ["AGENT_SOCKETS_VOLUME"] = "some-volume"
    properties = build_web_api_properties()
    assert properties.alembic_ini_path == Path("/migrations/alembic.ini")
    assert properties.alembic_migrations_path == Path("/migrations")
    assert properties.app_sources_path == Path("/appsources")
    assert properties.runs_path == Path("/runs")
    assert properties.most_runs_at_once == 10
    assert properties.agent_host == OctoponAgentHost.DOCKER
    assert properties.agent_redis_url == "unix:///sockets/redis.sock"
    assert properties.agent_image == "some-image"
    assert properties.agent_sockets_volume == "some-volume"


def test_a_worker_gets_to_know_what_it_needs() -> None:
    """And no more. One that pretends has no use for a key."""
    os.environ["ANTHROPIC_API_KEY"] = "a-key"
    os.environ["AGENT_HOST"] = "docker"
    properties = build_web_api_properties()

    assert properties.worker_environment(OctoponAgentBackend.PRETEND) == {
        "AGENT": "pretend",
        "REDIS_URL": "redis://127.0.0.1:8106",
    }
    assert properties.worker_environment(OctoponAgentBackend.CLAUDE) == {
        "AGENT": "claude",
        "AGENT_MODEL": "sonnet",
        "ANTHROPIC_API_KEY": "a-key",
        "REDIS_URL": "redis://127.0.0.1:8106",
    }


@pytest.mark.parametrize(
    ("host", "key", "problem"),
    [
        ("process", "a-key", "only works in a container"),
        ("docker", "FAKEFAKE", "needs a key"),
        ("docker", "", "needs a key"),
    ],
)
def test_claude_does_not_work_anywhere(host: str, key: str, problem: str) -> None:
    """It could do anything to the machine, if it were not in a container."""
    os.environ["AGENT_HOST"] = host
    os.environ["ANTHROPIC_API_KEY"] = key

    with pytest.raises(Exception, match=problem):
        build_web_api_properties().worker_environment(OctoponAgentBackend.CLAUDE)


def test_it_has_the_keys_that_notifications_are_sent_with(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """They are those of the server, and what sends them finds out which are real."""
    monkeypatch.setenv("HOSTED_GLOBAL_WEBUI_URL", "https://app.example.com")
    monkeypatch.setenv("BUNDLE_ID", "com.example.mobile")
    monkeypatch.setenv("APPLE_TEAM_ID", "TEAM")
    monkeypatch.setenv("APPLE_PUSH_KEY_ID", "KEY")
    properties = build_web_api_properties()
    assert properties.web_push_private_key == "FAKEFAKE"
    assert properties.web_push_contact_url == "https://app.example.com"
    assert properties.apple_team_id == "TEAM"
    assert properties.apple_push_key_id == "KEY"
    assert properties.apple_push_private_key == "FAKEFAKE"
    assert properties.apple_app_id == "com.example.mobile"
    assert properties.firebase_service_account == "FAKEFAKE"
