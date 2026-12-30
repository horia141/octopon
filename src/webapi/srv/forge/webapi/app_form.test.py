"""Tests for ThoughtForge as a web API."""

from unittest.mock import Mock

import forge.core
import forge.webapi.commands
import pytest
from forge.core.env import Env
from forge.core.ports import ForgePorts
from forge.core.testing.fake_database_check import FakeDatabaseCheck
from forge.core.testing.global_properties import make_global_properties
from forge.webapi.app_form import ForgeWebApiAppForm
from forge.webapi.service_properties import ForgeWebApiProperties
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.time_provider import PerRequestTimeProvider
from starlette.testclient import TestClient


def _app_form(env: Env = Env.LOCAL, database_works: bool = True) -> ForgeWebApiAppForm:
    return ForgeWebApiAppForm.build_from_module_root(
        ForgePorts(Mock(), FakeDatabaseCheck(database_works)),
        make_global_properties(env),
        ForgeWebApiProperties("127.0.0.1", 8104, "postgresql://a", "key"),
        PerRequestTimeProvider(),
        ModuleExplorerRealmCodecRegistry.build_from_module_root(forge.core),
        Mock(),
        Mock(),
        Mock(),
        Mock(),
        forge.webapi.commands,
        forge.core,
    )


def test_listens_where_it_is_told_to() -> None:
    """Its settings say where."""
    app_form = _app_form()
    assert (app_form.host, app_form.port) == ("127.0.0.1", 8104)


@pytest.mark.parametrize("works", [True, False])
def test_serves_the_health_check(works: bool) -> None:
    """To anybody."""
    client = TestClient(_app_form(database_works=works).asgi_app())
    response = client.post("/health-check", json={})
    assert response.status_code == 200
    assert response.json() == {"database_works": works}


def test_says_that_it_is_up_even_if_the_database_is_not() -> None:
    """Starting the server again does not help the database."""
    client = TestClient(_app_form(database_works=False).asgi_app())
    assert client.get("/healthz").status_code == 200


def test_describes_itself_to_developers() -> None:
    """The TypeScript client is generated from this."""
    description = TestClient(_app_form().asgi_app()).get("/openapi.json").json()
    assert description["info"]["title"] == "A tool"
    assert description["info"]["version"] == "1.2.3"
    assert "/health-check" in description["paths"]


@pytest.mark.parametrize("env", [Env.STAGING, Env.PRODUCTION])
def test_does_not_describe_itself_to_others(env: Env) -> None:
    """Where they can reach it."""
    client = TestClient(_app_form(env).asgi_app())
    assert client.get("/openapi.json").status_code == 404
    assert client.get("/docs").status_code == 404
