"""Configuration for the ThoughtForge WebAPI."""

import abc
import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Generic, TypeVar, cast

from fastapi import HTTPException, Request, Response
from jupiter.framework.appform.webapi.appform import WebApiAppForm
from jupiter.framework.appform.webapi.commands import (
    GuestMutationCommand,
    GuestReadonlyCommand,
    LoggedInMutationCommand,
    LoggedInReadonlyCommand,
)
from jupiter.framework.appform.webapi.exception import WebApiExceptionHandler
from jupiter.framework.auth.auth_token_ext import (
    AuthTokenExt,
    AuthTokenExtDatabaseDecoder,
)
from jupiter.framework.base.trace_id import TRACE_ID_HEADER, TraceId
from jupiter.framework.realm.standard import _StandardEnumValueDatabaseDecoder
from jupiter.framework.service_properties import ServiceProperties
from jupiter.framework.sqlalchemy_async_url import normalized_async_sqlalchemy_db_url
from jupiter.framework.use_case_io import UseCaseArgsBase, UseCaseResultBase
from jupiter.framework.utils.find_up_the_dir_tree import find_up_the_dir_tree
from octopon.core.app import (
    AppCore,
    AppDistribution,
    AppPlatform,
    AppShell,
    AppVersion,
    AppVersionDatabaseDecoder,
)
from octopon.core.backend_blend import (
    OctoponEmailVerificationStrategy,
    OctoponNotificationsBackend,
    OctoponWebApiEmailSender,
)
from octopon.core.config import (
    OctoponComponentProperties,
    OctoponGlobalProperties,
    OctoponGuestMutationContext,
    OctoponGuestMutationUseCase,
    OctoponGuestReadonlyContext,
    OctoponGuestReadonlyUseCase,
    OctoponGuestSession,
    OctoponLoggedInMutationContext,
    OctoponLoggedInMutationUseCase,
    OctoponLoggedInReadonlyContext,
    OctoponLoggedInReadonlyUseCase,
    OctoponLoggedInSession,
    OctoponPorts,
    load_config_project_env,
)
from starlette.status import HTTP_401_UNAUTHORIZED

UNIVERSE_HEADER: Final[str] = "X-Octopon-Universe"
ENV_HEADER: Final[str] = "X-Octopon-Env"
INSTANCE_HEADER: Final[str] = "X-Octopon-Instance"
VERSION_HEADER: Final[str] = "X-Octopon-Version"
FRONTDOOR_HEADER: Final[str] = "X-Octopon-FrontDoor"

_AUTH_TOKEN_EXT_DECODER = AuthTokenExtDatabaseDecoder()
_APP_VERSION_DECODER = AppVersionDatabaseDecoder()
_APP_SHELL_DECODER = _StandardEnumValueDatabaseDecoder(AppShell)
_APP_PLATFORM_DECODER = _StandardEnumValueDatabaseDecoder(AppPlatform)
_APP_DISTRIBUTION_DECODER = _StandardEnumValueDatabaseDecoder(AppDistribution)

_OctoponGuestMutationUseCaseT = TypeVar(
    "_OctoponGuestMutationUseCaseT",
    bound=OctoponGuestMutationUseCase[UseCaseArgsBase, UseCaseResultBase | None],
)
_OctoponGuestReadonlyUseCaseT = TypeVar(
    "_OctoponGuestReadonlyUseCaseT",
    bound=OctoponGuestReadonlyUseCase[UseCaseArgsBase, UseCaseResultBase | None],
)
_OctoponLoggedInMutationUseCaseT = TypeVar(
    "_OctoponLoggedInMutationUseCaseT",
    bound=OctoponLoggedInMutationUseCase[UseCaseArgsBase, UseCaseResultBase | None],
)
_OctoponLoggedInReadonlyUseCaseT = TypeVar(
    "_OctoponLoggedInReadonlyUseCaseT",
    bound=OctoponLoggedInReadonlyUseCase[UseCaseArgsBase, UseCaseResultBase | None],
)
_UseCaseResultT = TypeVar("_UseCaseResultT", bound=UseCaseResultBase | None)
_ExceptionT = TypeVar("_ExceptionT", bound=Exception)

LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class OctoponWebApiProperties(ServiceProperties):
    """Properties of the ThoughtForge Web API."""

    host: str
    port: int
    postgres_db_url: str
    alembic_ini_path: Path
    alembic_migrations_path: Path
    # The folder with the repositories of the apps.
    app_sources_path: Path
    # The folder with what they are made from.
    templates_path: Path
    redis_url: str
    # The folder with what happened in the runs of agents.
    runs_path: Path
    auth_token_secret: str
    email_sender_backend: OctoponWebApiEmailSender
    resend_api_key: str
    resend_from_email: str
    google_client_id: str
    google_client_secret: str
    google_refresh_token_encryption_key: str
    apple_team_id: str
    apple_key_id: str
    apple_services_id: str
    apple_native_client_id: str
    apple_private_key: str
    apple_refresh_token_encryption_key: str
    # What sends notifications. None for a channel that this copy does not have.
    web_push_private_key: str | None
    # Whom a push service can turn to about what we send.
    web_push_contact_url: str
    apple_push_key_id: str | None
    apple_push_private_key: str | None
    firebase_service_account: str | None


def build_web_api_properties(
    global_properties: OctoponGlobalProperties,
) -> OctoponWebApiProperties:
    """Build the web api properties from the environment.

    The global properties are what decide which of the settings are needed, so
    a setting that is needed and missing stops the process here.
    """
    service_config_path = find_up_the_dir_tree(Path(__file__).parent, "Config.project")
    load_config_project_env(service_config_path)

    host = cast(str, os.getenv("HOST"))
    port = int(cast(str, os.getenv("PORT")))
    postgres_db_url = normalized_async_sqlalchemy_db_url(
        os.getenv("POSTGRES_DB_URL"),
        async_engine_scheme="postgresql+asyncpg",
        label="Postgres",
    )
    alembic_ini_path = Path(cast(str, os.getenv("ALEMBIC_INI_PATH")))
    alembic_migrations_path = Path(cast(str, os.getenv("ALEMBIC_MIGRATIONS_PATH")))
    app_sources_path = Path(cast(str, os.getenv("APP_SOURCES_PATH")))
    templates_path = Path(cast(str, os.getenv("TEMPLATES_PATH")))
    redis_url = cast(str, os.getenv("REDIS_URL"))
    runs_path = Path(cast(str, os.getenv("RUNS_PATH")))
    auth_token_secret = cast(str, os.getenv("AUTH_TOKEN_SECRET"))
    email_sender_backend = OctoponWebApiEmailSender(
        cast(str, os.getenv("WEBAPI_EMAIL_SENDER"))
    )
    resend_api_key = cast(str, os.getenv("RESEND_API_KEY"))
    resend_from_email = cast(str, os.getenv("RESEND_FROM_EMAIL"))

    google_client_id = cast(str, os.getenv("GOOGLE_CLIENT_ID"))
    google_client_secret = cast(str, os.getenv("GOOGLE_CLIENT_SECRET"))
    google_refresh_token_encryption_key = cast(
        str, os.getenv("GOOGLE_REFRESH_TOKEN_ENCRYPTION_KEY")
    )

    apple_team_id = cast(str, os.getenv("APPLE_TEAM_ID"))
    apple_key_id = cast(str, os.getenv("APPLE_KEY_ID"))
    apple_services_id = cast(str, os.getenv("APPLE_SERVICES_ID"))
    # What the mobile app is to Apple, for signing in and for notifications.
    apple_native_client_id = cast(str, os.getenv("BUNDLE_ID"))
    apple_private_key = cast(str, os.getenv("APPLE_PRIVATE_KEY"))
    apple_refresh_token_encryption_key = cast(
        str, os.getenv("APPLE_REFRESH_TOKEN_ENCRYPTION_KEY")
    )

    web_push_private_key = _real_key("WEB_PUSH_PRIVATE_KEY")
    web_push_contact_url = cast(str, os.getenv("HOSTED_GLOBAL_WEBUI_URL"))
    apple_push_key_id = _real_key("APPLE_PUSH_KEY_ID")
    apple_push_private_key = _real_key("APPLE_PUSH_PRIVATE_KEY")
    firebase_service_account = _real_key("FIREBASE_SERVICE_ACCOUNT")

    # The fake key is in git, so with it anybody could sign in as anybody.
    if global_properties.env.is_live and auth_token_secret in ("", "FAKEFAKE"):
        raise Exception(
            f"A real AUTH_TOKEN_SECRET is required when ENV={global_properties.env}"
        )

    if email_sender_backend == OctoponWebApiEmailSender.RESEND:
        if resend_api_key in ("", "FAKEFAKE"):
            raise Exception(
                "A real RESEND_API_KEY is required when WEBAPI_EMAIL_SENDER=resend"
            )
    elif (
        global_properties.env.is_live
        and global_properties.email_verification_strategy
        == OctoponEmailVerificationStrategy.VERIFY
    ):
        # Only a local instance prints the codes, so here nobody could get in.
        raise Exception(
            "WEBAPI_EMAIL_SENDER=resend is required when "
            f"EMAIL_VERIFICATION_STRATEGY=verify and ENV={global_properties.env}"
        )

    if global_properties.notifications_backend == OctoponNotificationsBackend.PUSH:
        apple_push = (apple_push_key_id, apple_push_private_key)
        if apple_push != (None, None) and None in (
            *apple_push,
            _real_key("APPLE_TEAM_ID"),
        ):
            raise Exception(
                "APPLE_PUSH_KEY_ID, APPLE_PUSH_PRIVATE_KEY and APPLE_TEAM_ID go together"
            )
        if (web_push_private_key, *apple_push, firebase_service_account) == (None,) * 4:
            raise Exception(
                "A real WEB_PUSH_PRIVATE_KEY, APPLE_PUSH_PRIVATE_KEY or "
                "FIREBASE_SERVICE_ACCOUNT is required when NOTIFICATIONS=push. "
                "To make the first: mise run generate-web-push-key"
            )

    if not alembic_ini_path.is_absolute():
        alembic_ini_path = find_up_the_dir_tree(Path(__file__).parent, alembic_ini_path)
    if not alembic_migrations_path.is_absolute():
        alembic_migrations_path = find_up_the_dir_tree(
            Path(__file__).parent, alembic_migrations_path
        )
    if not templates_path.is_absolute():
        templates_path = find_up_the_dir_tree(Path(__file__).parent, templates_path)

    # These are made when they are needed, so they may not be there yet.
    if not app_sources_path.is_absolute():
        app_sources_path = (service_config_path.parent / app_sources_path).resolve()
    if not runs_path.is_absolute():
        runs_path = (service_config_path.parent / runs_path).resolve()

    return OctoponWebApiProperties(
        host=host,
        port=port,
        postgres_db_url=postgres_db_url,
        alembic_ini_path=alembic_ini_path,
        alembic_migrations_path=alembic_migrations_path,
        app_sources_path=app_sources_path,
        templates_path=templates_path,
        redis_url=redis_url,
        runs_path=runs_path,
        auth_token_secret=auth_token_secret,
        email_sender_backend=email_sender_backend,
        resend_api_key=resend_api_key,
        resend_from_email=resend_from_email,
        google_client_id=google_client_id,
        google_client_secret=google_client_secret,
        google_refresh_token_encryption_key=google_refresh_token_encryption_key,
        apple_team_id=apple_team_id,
        apple_key_id=apple_key_id,
        apple_services_id=apple_services_id,
        apple_native_client_id=apple_native_client_id,
        apple_private_key=apple_private_key,
        apple_refresh_token_encryption_key=apple_refresh_token_encryption_key,
        web_push_private_key=web_push_private_key,
        web_push_contact_url=web_push_contact_url,
        apple_push_key_id=apple_push_key_id,
        apple_push_private_key=apple_push_private_key,
        firebase_service_account=firebase_service_account,
    )


def _real_key(name: str) -> str | None:
    """A key from the environment, or None if it is only the fake one that is in git."""
    key = os.getenv(name, "").strip()
    return None if key in ("", "FAKEFAKE") else key


class OctoponGuestMutationCommand(
    GuestMutationCommand[
        _OctoponGuestMutationUseCaseT,
        OctoponGlobalProperties,
        OctoponWebApiProperties,
        OctoponGuestSession,
        OctoponGuestMutationContext,
        _UseCaseResultT,
    ],
    Generic[_OctoponGuestMutationUseCaseT, _UseCaseResultT],
):
    """A guest mutation command tailored to ThoughtForge."""

    def _build_session(self, request: Request) -> OctoponGuestSession:
        """Build the session."""
        return _guest_session(request)


class OctoponGuestReadonlyCommand(
    GuestReadonlyCommand[
        _OctoponGuestReadonlyUseCaseT,
        OctoponGlobalProperties,
        OctoponWebApiProperties,
        OctoponGuestSession,
        OctoponGuestReadonlyContext,
        _UseCaseResultT,
    ],
    Generic[_OctoponGuestReadonlyUseCaseT, _UseCaseResultT],
):
    """A guest readonly command tailored to ThoughtForge."""

    def _build_session(self, request: Request) -> OctoponGuestSession:
        """Build the session."""
        return _guest_session(request)


class OctoponLoggedInMutationCommand(
    LoggedInMutationCommand[
        _OctoponLoggedInMutationUseCaseT,
        OctoponGlobalProperties,
        OctoponWebApiProperties,
        OctoponLoggedInSession,
        OctoponLoggedInMutationContext,
        _UseCaseResultT,
    ],
    Generic[_OctoponLoggedInMutationUseCaseT, _UseCaseResultT],
):
    """A logged in mutation command tailored to ThoughtForge."""

    def _build_session(self, request: Request) -> OctoponLoggedInSession:
        """Build the session."""
        return _logged_in_session(request)


class OctoponLoggedInReadonlyCommand(
    LoggedInReadonlyCommand[
        _OctoponLoggedInReadonlyUseCaseT,
        OctoponGlobalProperties,
        OctoponWebApiProperties,
        OctoponLoggedInSession,
        OctoponLoggedInReadonlyContext,
        _UseCaseResultT,
    ],
    Generic[_OctoponLoggedInReadonlyUseCaseT, _UseCaseResultT],
):
    """A logged in readonly command tailored to ThoughtForge."""

    def _build_session(self, request: Request) -> OctoponLoggedInSession:
        """Build the session."""
        return _logged_in_session(request)


class OctoponExceptionHandler(
    WebApiExceptionHandler[
        OctoponGlobalProperties, OctoponWebApiProperties, _ExceptionT
    ],
    abc.ABC,
    Generic[_ExceptionT],
):
    """A ThoughtForge exception handler."""

    def on_exception(self, exc: _ExceptionT) -> None:
        """Log handled exceptions in non-production environments."""
        if self._global_properties.env.is_development:
            LOGGER.error(
                "WebAPI exception %s: %s",
                self._exception_type.__name__,
                exc,
                exc_info=exc,
            )


class OctoponWebApiAppForm(
    WebApiAppForm[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponWebApiProperties,
        OctoponComponentProperties,
    ]
):
    """A ThoughtForge web api app form."""

    @property
    def api_description(self) -> str:
        """The description of the app."""
        return self._global_properties.description

    @property
    def api_version(self) -> str:
        """The version of the app."""
        return str(self._global_properties.version)

    @property
    def host(self) -> str:
        """The host of the app."""
        return self._service_properties.host

    @property
    def port(self) -> int:
        """The port of the app."""
        return self._service_properties.port

    @property
    def is_live(self) -> bool:
        """Whether the app is live."""
        return self._global_properties.env.is_live

    def add_headers_to_response(self, response: Response) -> None:
        """Add the headers to the response."""
        response.headers[UNIVERSE_HEADER] = str(self._global_properties.universe)
        response.headers[ENV_HEADER] = self._global_properties.env.value
        response.headers[INSTANCE_HEADER] = str(self._global_properties.instance)
        response.headers[VERSION_HEADER] = self.api_version


def _guest_session(request: Request) -> OctoponGuestSession:
    """The session of a request anyone may make, with the caller's token if it has one."""
    return OctoponGuestSession(
        _extract_component_from_frontdoor(request),
        _extract_trace_id(request),
        _extract_auth_token_ext(request),
    )


def _logged_in_session(request: Request) -> OctoponLoggedInSession:
    """The session of a request only a signed in caller may make."""
    auth_token_ext = _extract_auth_token_ext(request)
    if auth_token_ext is None:
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return OctoponLoggedInSession(
        _extract_component_from_frontdoor(request),
        _extract_trace_id(request),
        auth_token_ext,
    )


def _extract_auth_token_ext(request: Request) -> AuthTokenExt | None:
    """Extract the auth token ext from the request."""
    authorization_header = request.headers.get("Authorization")
    if authorization_header is None:
        return None
    scheme, _, param = authorization_header.partition(" ")
    if scheme.lower() != "bearer" or not param:
        return None
    return _AUTH_TOKEN_EXT_DECODER.decode(param)


def _extract_trace_id(request: Request) -> TraceId:
    """Extract the trace id from the request."""
    return TraceId.from_header_or_new(request.headers.get(TRACE_ID_HEADER))


def _extract_component_from_frontdoor(request: Request) -> OctoponComponentProperties:
    """Extract the app component from the frontdoor."""
    frontdoor_raw = request.headers.get(FRONTDOOR_HEADER)
    app_client_version = AppVersion("0.0.1")
    app_shell = AppShell.BROWSER
    app_platform = AppPlatform.DESKTOP_MACOS
    app_distribution = AppDistribution.WEB
    if frontdoor_raw is not None:
        bits = frontdoor_raw.split(":")
        if len(bits) == 4:
            app_client_version = _APP_VERSION_DECODER.decode(bits[0])
            app_shell = _APP_SHELL_DECODER.decode(bits[1])
            app_platform = _APP_PLATFORM_DECODER.decode(bits[2])
            app_distribution = _APP_DISTRIBUTION_DECODER.decode(bits[3])
    return OctoponComponentProperties.for_app(
        core=_infer_app_core_from_shell(app_shell),
        the_shell=app_shell,
        platform=app_platform,
        distribution=app_distribution,
        version=app_client_version,
    )


def _infer_app_core_from_shell(app_shell: AppShell) -> AppCore:
    """Infer the AppCore from the AppShell value."""
    if app_shell == AppShell.API:
        return AppCore.API
    else:
        return AppCore.WEBUI
