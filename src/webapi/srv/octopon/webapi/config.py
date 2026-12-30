"""How the server configures the framework: its settings, and how it serves the use cases."""

from dataclasses import dataclass
from typing import Final, Generic, TypeVar

from fastapi import HTTPException, Request
from jupiter.framework.appform.webapi.appform import WebApiAppForm
from jupiter.framework.appform.webapi.commands import (
    GuestMutationCommand,
    GuestReadonlyCommand,
    LoggedInMutationCommand,
    LoggedInReadonlyCommand,
)
from jupiter.framework.auth.auth_token_ext import AuthTokenExt
from jupiter.framework.base.trace_id import TRACE_ID_HEADER, TraceId
from jupiter.framework.component_properties import ComponentProperties
from jupiter.framework.service_properties import ServiceProperties
from jupiter.framework.use_case import (
    GuestMutationContext,
    GuestMutationUseCase,
    GuestReadonlyContext,
    GuestSession,
    LoggedInMutationContext,
    LoggedInMutationUseCase,
    LoggedInReadonlyContext,
    LoggedInReadonlyUseCase,
    LoggedInSession,
)
from jupiter.framework.use_case_io import UseCaseArgsBase, UseCaseResultBase
from jupiter.framework.value import EnumValue
from octopon.core.config import (
    OctoponGlobalProperties,
    OctoponGuestReadonlyUseCase,
    OctoponPorts,
    required_variable,
)
from octopon.core.env import Env
from starlette.status import HTTP_401_UNAUTHORIZED

_FAKE_KEY: Final[str] = "FAKEFAKE"

_ResultT = TypeVar("_ResultT", bound=UseCaseResultBase | None)
_GuestMutationT = TypeVar(
    "_GuestMutationT",
    bound=GuestMutationUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        ComponentProperties,
        GuestSession,
        GuestMutationContext,
        UseCaseArgsBase,
        UseCaseResultBase | None,
    ],
)
_GuestReadonlyT = TypeVar(
    "_GuestReadonlyT",
    bound=OctoponGuestReadonlyUseCase[UseCaseArgsBase, UseCaseResultBase | None],
)
_LoggedInMutationT = TypeVar(
    "_LoggedInMutationT",
    bound=LoggedInMutationUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        ComponentProperties,
        LoggedInSession,
        LoggedInMutationContext,
        UseCaseArgsBase,
        UseCaseResultBase | None,
    ],
)
_LoggedInReadonlyT = TypeVar(
    "_LoggedInReadonlyT",
    bound=LoggedInReadonlyUseCase[
        OctoponPorts,
        OctoponGlobalProperties,
        ComponentProperties,
        LoggedInSession,
        LoggedInReadonlyContext,
        UseCaseArgsBase,
        UseCaseResultBase | None,
    ],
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


@dataclass(frozen=True)
class OctoponWebApiProperties(ServiceProperties):
    """The settings that only the server has."""

    host: str
    port: int
    postgres_db_url: str
    auth_token_secret: str


def build_service_properties(env: Env) -> OctoponWebApiProperties:
    """What the environment says, once the config files are read into it."""
    auth_token_secret = required_variable("AUTH_TOKEN_SECRET")
    # That one is in git, so with it anybody could sign in as anybody.
    if env.is_live and auth_token_secret == _FAKE_KEY:
        raise ValueError(f"AUTH_TOKEN_SECRET has to be a real key in {env.value}")
    return OctoponWebApiProperties(
        host=required_variable("HOST"),
        port=int(required_variable("PORT")),
        postgres_db_url=required_variable("POSTGRES_DB_URL"),
        auth_token_secret=auth_token_secret,
    )


def guest_session(request: Request, version: str) -> GuestSession:
    """The session of somebody who may be signed in, or not."""
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    return GuestSession(
        component_properties=OctoponComponentProperties("webapi", version),
        trace_id=TraceId.from_header_or_new(request.headers.get(TRACE_ID_HEADER)),
        auth_token_ext=(
            AuthTokenExt(token) if scheme.lower() == "bearer" and token else None
        ),
    )


def logged_in_session(request: Request, version: str) -> LoggedInSession:
    """The session of somebody who is signed in. Others are refused."""
    guest = guest_session(request, version)
    if guest.auth_token_ext is None:
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="Not signed in",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return LoggedInSession(
        component_properties=guest.component_properties,
        trace_id=guest.trace_id,
        auth_token_ext=guest.auth_token_ext,
    )


# The framework finds the four kinds of command in this one module. There are no use cases for
# people who are signed in yet, nor any that change something, so those take the framework's.


class OctoponGuestMutationCommand(
    GuestMutationCommand[
        _GuestMutationT,
        OctoponGlobalProperties,
        OctoponWebApiProperties,
        GuestSession,
        GuestMutationContext,
        _ResultT,
    ],
    Generic[_GuestMutationT, _ResultT],
):
    """Something that anybody can change."""

    def _build_session(self, request: Request) -> GuestSession:
        return guest_session(request, self._global_properties.version)


class OctoponGuestReadonlyCommand(
    GuestReadonlyCommand[
        _GuestReadonlyT,
        OctoponGlobalProperties,
        OctoponWebApiProperties,
        GuestSession,
        GuestReadonlyContext,
        _ResultT,
    ],
    Generic[_GuestReadonlyT, _ResultT],
):
    """Something that anybody can ask."""

    def _build_session(self, request: Request) -> GuestSession:
        return guest_session(request, self._global_properties.version)


class OctoponLoggedInMutationCommand(
    LoggedInMutationCommand[
        _LoggedInMutationT,
        OctoponGlobalProperties,
        OctoponWebApiProperties,
        LoggedInSession,
        LoggedInMutationContext,
        _ResultT,
    ],
    Generic[_LoggedInMutationT, _ResultT],
):
    """Something that somebody who is signed in can change."""

    def _build_session(self, request: Request) -> LoggedInSession:
        return logged_in_session(request, self._global_properties.version)


class OctoponLoggedInReadonlyCommand(
    LoggedInReadonlyCommand[
        _LoggedInReadonlyT,
        OctoponGlobalProperties,
        OctoponWebApiProperties,
        LoggedInSession,
        LoggedInReadonlyContext,
        _ResultT,
    ],
    Generic[_LoggedInReadonlyT, _ResultT],
):
    """Something that somebody who is signed in can ask."""

    def _build_session(self, request: Request) -> LoggedInSession:
        return logged_in_session(request, self._global_properties.version)


class OctoponWebApiAppForm(
    WebApiAppForm[
        OctoponPorts,
        OctoponGlobalProperties,
        OctoponWebApiProperties,
        OctoponComponentProperties,
    ]
):
    """ThoughtForge, as a web API."""

    @property
    def api_description(self) -> str:
        """What it is."""
        return self._global_properties.description

    @property
    def api_version(self) -> str:
        """The version of ThoughtForge."""
        return self._global_properties.version

    @property
    def host(self) -> str:
        """The address to listen at."""
        return self._service_properties.host

    @property
    def port(self) -> int:
        """The port to listen at."""
        return self._service_properties.port

    @property
    def is_live(self) -> bool:
        """Whether others can reach it, who then do not get to see its description."""
        return self._global_properties.env.is_live
