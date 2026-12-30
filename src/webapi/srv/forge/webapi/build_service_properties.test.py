"""Tests for reading the settings of the server."""

import pytest
from forge.core.env import Env
from forge.webapi.build_service_properties import build_service_properties
from forge.webapi.service_properties import ForgeWebApiProperties


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """What `Config.project` has."""
    monkeypatch.setenv("HOST", "127.0.0.1")
    monkeypatch.setenv("PORT", "8104")
    monkeypatch.setenv("POSTGRES_DB_URL", "postgresql://a")
    monkeypatch.setenv("AUTH_TOKEN_SECRET", "FAKEFAKE")


def test_reads_the_environment() -> None:
    """A fake key is good enough on the machine of a developer."""
    assert build_service_properties(Env.LOCAL) == ForgeWebApiProperties(
        "127.0.0.1", 8104, "postgresql://a", "FAKEFAKE"
    )


@pytest.mark.parametrize("env", [Env.STAGING, Env.PRODUCTION])
def test_needs_a_real_key_where_others_can_reach_it(
    env: Env, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The fake one is in git."""
    with pytest.raises(ValueError, match="AUTH_TOKEN_SECRET has to be a real key"):
        build_service_properties(env)
    monkeypatch.setenv("AUTH_TOKEN_SECRET", "real")
    assert build_service_properties(env).auth_token_secret == "real"
