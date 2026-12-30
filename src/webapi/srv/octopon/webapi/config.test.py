"""Tests for how the server configures the framework."""

from typing import Any
from unittest.mock import Mock

import octopon.core
import octopon.webapi.config
import pytest
from fastapi import HTTPException, Request
from jupiter.framework.auth.auth_token_ext import AuthTokenExt
from jupiter.framework.base.trace_id import TRACE_ID_HEADER, TraceId
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.time_provider import PerRequestTimeProvider
from octopon.core.config import OctoponPorts
from octopon.core.env import Env
from octopon.core.testing.config import FakeDatabaseCheck, make_global_properties
from octopon.webapi.config import (
    OctoponComponentProperties,
    OctoponGuestMutationCommand,
    OctoponGuestReadonlyCommand,
    OctoponLoggedInMutationCommand,
    OctoponLoggedInReadonlyCommand,
    OctoponWebApiAppForm,
    OctoponWebApiProperties,
    build_service_properties,
    guest_session,
    logged_in_session,
)
from starlette.testclient import TestClient


def _make_request(headers: dict[str, str]) -> Request:
    """A request with these headers, and nothing else."""
    raw = [(name.lower().encode(), value.encode()) for name, value in headers.items()]
    return Request({"type": "http", "headers": raw})


def test_history_has_its_name_and_version() -> None:
    """So that a change can be traced to a release."""
    properties = OctoponComponentProperties("webapi", "1.2.3")
    assert properties.as_event_source() == "webapi@1.2.3"


def test_every_program_can_do_everything() -> None:
    """Whatever it is asked."""
    properties = OctoponComponentProperties("webapi", "1.2.3")
    assert properties.allows(None, None)
    assert properties.allows([Env.LOCAL], [Env.LOCAL])


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """What `Config.project` has."""
    monkeypatch.setenv("HOST", "127.0.0.1")
    monkeypatch.setenv("PORT", "8104")
    monkeypatch.setenv("POSTGRES_DB_URL", "postgresql://a")
    monkeypatch.setenv("AUTH_TOKEN_SECRET", "FAKEFAKE")


def test_settings_are_read_from_the_environment() -> None:
    """A fake key is good enough on the machine of a developer."""
    assert build_service_properties(Env.LOCAL) == OctoponWebApiProperties(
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


def test_a_guest_session_has_what_the_request_says() -> None:
    """The token, and what to find it by in the logs."""
    trace_id = TraceId.new()
    session = guest_session(
        _make_request(
            {
                "Authorization": "Bearer abc",
                TRACE_ID_HEADER: trace_id.the_trace_id,
            }
        ),
        "1.2.3",
    )
    assert session.auth_token_ext == AuthTokenExt("abc")
    assert session.trace_id == trace_id
    assert session.component_properties == OctoponComponentProperties("webapi", "1.2.3")


@pytest.mark.parametrize(
    "headers",
    [{}, {"Authorization": "Basic abc"}, {"Authorization": "Bearer"}],
    ids=["none", "another-kind", "empty"],
)
def test_a_guest_session_does_without_a_token(headers: dict[str, str]) -> None:
    """Somebody who is not signed in can ask too."""
    assert guest_session(_make_request(headers), "1").auth_token_ext is None


def test_a_logged_in_session_has_the_token_of_the_request() -> None:
    """Whether it is any good is for the use case to find out."""
    session = logged_in_session(_make_request({"Authorization": "Bearer abc"}), "1")
    assert session.auth_token_ext == AuthTokenExt("abc")


def test_a_logged_in_session_needs_a_token() -> None:
    """And says how to be."""
    with pytest.raises(HTTPException) as refused:
        logged_in_session(_make_request({}), "1")
    assert refused.value.status_code == 401
    assert refused.value.headers == {"WWW-Authenticate": "Bearer"}


_SELF = Mock(_global_properties=make_global_properties())
_SIGNED_IN = _make_request({"Authorization": "Bearer abc"})


@pytest.mark.parametrize(
    "command", [OctoponGuestMutationCommand, OctoponGuestReadonlyCommand]
)
def test_anybody_can_do_what_is_for_guests(
    command: type[OctoponGuestMutationCommand[Any, Any]],
) -> None:
    """Signed in or not."""
    assert command._build_session(_SELF, _make_request({})).auth_token_ext is None
    session = command._build_session(_SELF, _SIGNED_IN)
    assert session.auth_token_ext == AuthTokenExt("abc")
    assert session.component_properties.as_event_source() == "webapi@1.2.3"


@pytest.mark.parametrize(
    "command", [OctoponLoggedInMutationCommand, OctoponLoggedInReadonlyCommand]
)
def test_the_rest_needs_somebody_who_is_signed_in(
    command: type[OctoponLoggedInMutationCommand[Any, Any]],
) -> None:
    """Others are refused before the use case runs."""
    with pytest.raises(HTTPException):
        command._build_session(_SELF, _make_request({}))
    session = command._build_session(_SELF, _SIGNED_IN)
    assert session.auth_token_ext == AuthTokenExt("abc")
    assert session.component_properties.as_event_source() == "webapi@1.2.3"


def _app_form(
    env: Env = Env.LOCAL, database_works: bool = True
) -> OctoponWebApiAppForm:
    return OctoponWebApiAppForm.build_from_module_root(
        OctoponPorts(Mock(), FakeDatabaseCheck(database_works)),
        make_global_properties(env),
        OctoponWebApiProperties("127.0.0.1", 8104, "postgresql://a", "key"),
        PerRequestTimeProvider(),
        ModuleExplorerRealmCodecRegistry.build_from_module_root(octopon.core),
        Mock(),
        Mock(),
        Mock(),
        Mock(),
        octopon.webapi.config,
        octopon.core,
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
