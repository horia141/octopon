"""Tests for how the server configures the framework."""

import logging
import os
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import octopon.core
import octopon.webapi.config
import pytest
from fastapi import HTTPException, Request
from jupiter.framework.appform.webapi.exception import WebApiError
from jupiter.framework.auth.auth_token_ext import AuthTokenExt
from jupiter.framework.base.trace_id import TRACE_ID_HEADER, TraceId
from jupiter.framework.realm.standard import ModuleExplorerRealmCodecRegistry
from jupiter.framework.time_provider import PerRequestTimeProvider
from octopon.core.app import AppCore, AppDistribution, AppPlatform, AppShell, AppVersion
from octopon.core.backend_blend import (
    OctoponEmailVerificationStrategy,
    OctoponNotificationsBackend,
    OctoponWebApiEmailSender,
)
from octopon.core.config import (
    OctoponComponentProperties,
    OctoponGuestSession,
    OctoponLoggedInSession,
    OctoponPorts,
)
from octopon.core.env import Env
from octopon.core.testing.config import FakeDatabaseCheck, make_global_properties
from octopon.core.testing.recording_email_sender import RecordingEmailSender
from octopon.core.testing.recording_notification_sender import (
    RecordingNotificationSender,
)
from octopon.webapi.config import (
    ENV_HEADER,
    FRONTDOOR_HEADER,
    INSTANCE_HEADER,
    UNIVERSE_HEADER,
    VERSION_HEADER,
    OctoponExceptionHandler,
    OctoponGuestMutationCommand,
    OctoponGuestReadonlyCommand,
    OctoponLoggedInMutationCommand,
    OctoponLoggedInReadonlyCommand,
    OctoponWebApiAppForm,
    OctoponWebApiProperties,
    _guest_session,
    _logged_in_session,
    build_web_api_properties,
)
from starlette.testclient import TestClient

_PROPERTIES = OctoponWebApiProperties(
    host="127.0.0.1",
    port=8104,
    postgres_db_url="postgresql+asyncpg://a",
    alembic_ini_path=Path("/migrations/alembic.ini"),
    alembic_migrations_path=Path("/migrations"),
    app_sources_path=Path("/appsources"),
    templates_path=Path("/templates"),
    redis_url="redis://a",
    runs_path=Path("/runs"),
    auth_token_secret="key",
    email_sender_backend=OctoponWebApiEmailSender.NOOP,
    resend_api_key="key",
    resend_from_email="us@example.com",
    google_client_id="id",
    google_client_secret="key",
    google_refresh_token_encryption_key="key",
    apple_team_id="id",
    apple_key_id="id",
    apple_services_id="id",
    apple_native_client_id="com.example.mobile",
    apple_private_key="key",
    apple_refresh_token_encryption_key="key",
    web_push_private_key="key",
    web_push_contact_url="https://example.com",
    apple_push_key_id=None,
    apple_push_private_key=None,
    firebase_service_account=None,
)


@pytest.fixture()
def _clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """An environment that is thrown away, with nothing of the config in it."""
    monkeypatch.setattr(os, "environ", os.environ.copy())
    for name in (
        *("HOST", "PORT", "POSTGRES_DB_URL", "AUTH_TOKEN_SECRET"),
        *("ALEMBIC_INI_PATH", "ALEMBIC_MIGRATIONS_PATH", "APP_SOURCES_PATH"),
        *("REDIS_URL", "RUNS_PATH"),
        "TEMPLATES_PATH",
        *("WEBAPI_EMAIL_SENDER", "RESEND_API_KEY", "RESEND_FROM_EMAIL"),
        *("GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"),
        "GOOGLE_REFRESH_TOKEN_ENCRYPTION_KEY",
        *("APPLE_TEAM_ID", "APPLE_KEY_ID", "APPLE_SERVICES_ID", "APPLE_PRIVATE_KEY"),
        "APPLE_REFRESH_TOKEN_ENCRYPTION_KEY",
        *("WEB_PUSH_PRIVATE_KEY", "HOSTED_GLOBAL_WEBUI_URL"),
        *("APPLE_PUSH_KEY_ID", "APPLE_PUSH_PRIVATE_KEY", "FIREBASE_SERVICE_ACCOUNT"),
    ):
        os.environ.pop(name, None)


@pytest.mark.usefixtures("_clean_environment")
def test_the_properties_are_what_the_config_says() -> None:
    """And it says where the migrations are, wherever the server runs."""
    os.environ["AUTH_TOKEN_SECRET"] = "mine"
    os.environ["BUNDLE_ID"] = "com.example.mobile"
    properties = build_web_api_properties(make_global_properties())
    assert (properties.host, properties.port) == ("127.0.0.1", 8104)
    assert properties.postgres_db_url.startswith("postgresql+asyncpg://octopon:")
    assert properties.alembic_ini_path.is_file()
    assert (properties.alembic_migrations_path / "versions").is_dir()
    assert (properties.templates_path / "empty").is_dir()
    # Where run:srv puts it, for the instance dev.
    assert properties.app_sources_path == (
        properties.alembic_migrations_path.resolve().parents[2]
        / ".build-cache/run/dev/appsources"
    )
    assert properties.redis_url == "redis://:FAKEFAKE@127.0.0.1:8106"
    assert properties.runs_path == properties.app_sources_path.with_name("runs")
    # Apple knows the mobile app by what the phones do.
    assert properties.apple_native_client_id == "com.example.mobile"


@pytest.mark.usefixtures("_clean_environment")
def test_the_folders_can_be_somewhere_else() -> None:
    """As in an image, where a full path says where."""
    os.environ["ALEMBIC_INI_PATH"] = "/migrations/alembic.ini"
    os.environ["ALEMBIC_MIGRATIONS_PATH"] = "/migrations"
    os.environ["APP_SOURCES_PATH"] = "/appsources"
    os.environ["RUNS_PATH"] = "/runs"
    os.environ["TEMPLATES_PATH"] = "/templates"
    properties = build_web_api_properties(make_global_properties())
    assert properties.alembic_ini_path == Path("/migrations/alembic.ini")
    assert properties.alembic_migrations_path == Path("/migrations")
    assert properties.app_sources_path == Path("/appsources")
    assert properties.runs_path == Path("/runs")
    assert properties.templates_path == Path("/templates")


@pytest.mark.usefixtures("_clean_environment")
@pytest.mark.parametrize("env", [Env.STAGING, Env.PRODUCTION])
@pytest.mark.parametrize("fake", ["", "FAKEFAKE"])
def test_needs_a_real_key_where_others_can_reach_it(env: Env, fake: str) -> None:
    """The fake one is in git."""
    os.environ["AUTH_TOKEN_SECRET"] = fake
    with pytest.raises(Exception, match=f"is required when ENV={env.value}"):
        build_web_api_properties(make_global_properties(env=env))
    os.environ["AUTH_TOKEN_SECRET"] = "real"
    properties = build_web_api_properties(make_global_properties(env=env))
    assert properties.auth_token_secret == "real"


@pytest.mark.usefixtures("_clean_environment")
def test_sends_emails_only_with_a_real_key() -> None:
    """The fake one is in git, and Resend knows nothing of it."""
    os.environ["WEBAPI_EMAIL_SENDER"] = "resend"
    with pytest.raises(Exception, match="A real RESEND_API_KEY is required"):
        build_web_api_properties(make_global_properties())
    os.environ["RESEND_API_KEY"] = "real"
    properties = build_web_api_properties(make_global_properties())
    assert properties.email_sender_backend == OctoponWebApiEmailSender.RESEND
    assert properties.resend_api_key == "real"


@pytest.mark.usefixtures("_clean_environment")
def test_a_code_has_to_get_to_whoever_needs_it() -> None:
    """A local instance prints it, and any other has to send it."""
    os.environ["AUTH_TOKEN_SECRET"] = "real"
    verify = OctoponEmailVerificationStrategy.VERIFY
    build_web_api_properties(make_global_properties(email_verification_strategy=verify))
    live = make_global_properties(
        env=Env.PRODUCTION, email_verification_strategy=verify
    )
    with pytest.raises(Exception, match="WEBAPI_EMAIL_SENDER=resend is required"):
        build_web_api_properties(live)
    os.environ["WEBAPI_EMAIL_SENDER"] = "resend"
    os.environ["RESEND_API_KEY"] = "real"
    build_web_api_properties(live)


@pytest.mark.usefixtures("_clean_environment")
@pytest.mark.parametrize("fake", [" ", "FAKEFAKE"])
def test_sends_notifications_only_with_a_real_key(
    monkeypatch: pytest.MonkeyPatch, fake: str
) -> None:
    """Browsers are reached with it from then on, so it is not one that is in git."""
    monkeypatch.setenv("HOSTED_GLOBAL_WEBUI_URL", "https://app.example.com")
    push = make_global_properties(
        notifications_backend=OctoponNotificationsBackend.PUSH
    )
    os.environ["WEB_PUSH_PRIVATE_KEY"] = fake
    with pytest.raises(Exception, match="A real WEB_PUSH_PRIVATE_KEY, "):
        build_web_api_properties(push)
    build_web_api_properties(make_global_properties())
    os.environ["WEB_PUSH_PRIVATE_KEY"] = " real "
    properties = build_web_api_properties(push)
    assert properties.web_push_private_key == "real"
    assert properties.web_push_contact_url == "https://app.example.com"
    assert properties.apple_push_key_id is None
    assert properties.firebase_service_account is None


@pytest.mark.usefixtures("_clean_environment")
def test_can_send_notifications_to_only_some_devices() -> None:
    """Such as to those with Android alone, or with Apple's alone."""
    push = make_global_properties(
        notifications_backend=OctoponNotificationsBackend.PUSH
    )
    os.environ["FIREBASE_SERVICE_ACCOUNT"] = "{}"
    properties = build_web_api_properties(push)
    assert properties.firebase_service_account == "{}"
    assert properties.web_push_private_key is None

    del os.environ["FIREBASE_SERVICE_ACCOUNT"]
    os.environ["APPLE_TEAM_ID"] = "team"
    os.environ["APPLE_PUSH_KEY_ID"] = "id"
    os.environ["APPLE_PUSH_PRIVATE_KEY"] = "real"
    properties = build_web_api_properties(push)
    assert properties.apple_push_key_id == "id"
    assert properties.apple_push_private_key == "real"


@pytest.mark.usefixtures("_clean_environment")
@pytest.mark.parametrize(
    "missing", ["APPLE_TEAM_ID", "APPLE_PUSH_KEY_ID", "APPLE_PUSH_PRIVATE_KEY"]
)
def test_half_of_what_apple_wants_is_a_mistake(missing: str) -> None:
    """Rather than a channel that is quietly not there, even next to another."""
    os.environ["WEB_PUSH_PRIVATE_KEY"] = "real"
    for name in ("APPLE_TEAM_ID", "APPLE_PUSH_KEY_ID", "APPLE_PUSH_PRIVATE_KEY"):
        os.environ[name] = "FAKEFAKE" if name == missing else "real"
    with pytest.raises(Exception, match="go together"):
        build_web_api_properties(
            make_global_properties(
                notifications_backend=OctoponNotificationsBackend.PUSH
            )
        )


def _request(headers: dict[str, str]) -> Request:
    """A request with these headers, and nothing else."""
    raw = [(name.lower().encode(), value.encode()) for name, value in headers.items()]
    return Request({"type": "http", "headers": raw})


def _app(
    core: AppCore = AppCore.WEBUI,
    shell: AppShell = AppShell.BROWSER,
    platform: AppPlatform = AppPlatform.DESKTOP_MACOS,
    distribution: AppDistribution = AppDistribution.WEB,
    version: str = "0.0.1",
) -> OctoponComponentProperties:
    return OctoponComponentProperties.for_app(
        core, shell, platform, distribution, AppVersion(version)
    )


def test_a_guest_session_has_what_the_request_says() -> None:
    """The token, what to find it by in the logs, and the app it comes from."""
    trace_id = TraceId.new()
    session = _guest_session(
        _request(
            {
                "Authorization": "Bearer abc",
                TRACE_ID_HEADER: trace_id.the_trace_id,
                FRONTDOOR_HEADER: "2.0.1:browser:mobile-ios:web",
            }
        )
    )
    assert session.auth_token_ext == AuthTokenExt("abc")
    assert session.trace_id == trace_id
    assert session.component_properties == _app(
        platform=AppPlatform.MOBILE_IOS, version="2.0.1"
    )


@pytest.mark.parametrize(
    "headers",
    [{}, {"Authorization": "Basic abc"}, {"Authorization": "Bearer"}],
    ids=["none", "another-kind", "empty"],
)
def test_a_guest_session_does_without_a_token(headers: dict[str, str]) -> None:
    """Somebody who is not signed in can ask too."""
    assert _guest_session(_request(headers)).auth_token_ext is None


@pytest.mark.parametrize("headers", [{}, {FRONTDOOR_HEADER: "not:four"}])
def test_what_does_not_say_which_app_it_is_counts_as_a_browser(
    headers: dict[str, str],
) -> None:
    """Of the oldest version."""
    assert _guest_session(_request(headers)).component_properties == _app()


def test_the_api_is_an_app_of_its_own() -> None:
    """For what is not one of our apps."""
    session = _guest_session(_request({FRONTDOOR_HEADER: "1.0.0:api:api:api"}))
    assert session.component_properties == _app(
        AppCore.API, AppShell.API, AppPlatform.API, AppDistribution.API, "1.0.0"
    )


def test_a_logged_in_session_needs_a_token() -> None:
    """And says how to be."""
    with pytest.raises(HTTPException) as refused:
        _logged_in_session(_request({}))
    assert refused.value.status_code == 401
    assert refused.value.headers == {"WWW-Authenticate": "Bearer"}


@pytest.mark.parametrize(
    ("command", "kind"),
    [
        (OctoponGuestMutationCommand, OctoponGuestSession),
        (OctoponGuestReadonlyCommand, OctoponGuestSession),
        (OctoponLoggedInMutationCommand, OctoponLoggedInSession),
        (OctoponLoggedInReadonlyCommand, OctoponLoggedInSession),
    ],
)
def test_each_kind_of_command_builds_the_session_of_its_kind(
    command: Any, kind: type[OctoponGuestSession | OctoponLoggedInSession]
) -> None:
    """A guest one or a signed in one, from the request."""
    session = command._build_session(None, _request({"Authorization": "Bearer abc"}))
    assert isinstance(session, kind)
    assert session.auth_token_ext == AuthTokenExt("abc")


class _SomeHandler(OctoponExceptionHandler[ValueError]):
    @staticmethod
    def get_status_code() -> int:
        raise NotImplementedError

    def get_detail(self, exception: ValueError) -> WebApiError:
        raise NotImplementedError


@pytest.mark.parametrize(
    ("env", "logged"), [(Env.LOCAL, True), (Env.PRODUCTION, False)]
)
def test_a_handled_error_is_logged_only_in_development(
    caplog: pytest.LogCaptureFixture, env: Env, logged: bool
) -> None:
    """Where it is somebody working on ThoughtForge who sees it."""
    handler = _SomeHandler(make_global_properties(env=env), _PROPERTIES, ValueError)
    with caplog.at_level(logging.ERROR):
        handler.on_exception(ValueError("bad"))
    assert ("WebAPI exception ValueError: bad" in caplog.text) == logged


def _app_form(
    env: Env = Env.LOCAL,
    database_works: bool = True,
    notifications: OctoponNotificationsBackend = OctoponNotificationsBackend.NOOP,
) -> OctoponWebApiAppForm:
    return OctoponWebApiAppForm.build_from_module_root(
        OctoponPorts(
            domain_storage_engine=Mock(),
            database_check=FakeDatabaseCheck(database_works),
            email_sender=RecordingEmailSender(),
            notification_sender=RecordingNotificationSender(),
        ),
        make_global_properties(env=env, notifications_backend=notifications),
        _PROPERTIES,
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


def test_every_answer_says_which_instance_gave_it() -> None:
    """And its version."""
    headers = TestClient(_app_form().asgi_app()).get("/healthz").headers
    assert headers[UNIVERSE_HEADER] == "dev"
    assert headers[ENV_HEADER] == "local"
    assert headers[INSTANCE_HEADER] == "test"
    assert headers[VERSION_HEADER] == "1.2.3"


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


@pytest.mark.parametrize(
    ("notifications", "status"),
    [(OctoponNotificationsBackend.NOOP, 404), (OctoponNotificationsBackend.PUSH, 401)],
)
def test_has_notifications_only_where_they_are_sent(
    notifications: OctoponNotificationsBackend, status: int
) -> None:
    """Where they are, somebody has to be signed in."""
    client = TestClient(_app_form(notifications=notifications).asgi_app())
    assert client.post("/load-notifications", json={}).status_code == status
