"""How each kind of use case is served.

The framework finds all four in this one module. The programs of ThoughtForge have no use cases
for people who are signed in yet, nor those that change something, so these take the framework's.
"""

from typing import Generic, TypeVar

from fastapi import Request
from forge.core.component_properties import ForgeComponentProperties
from forge.core.global_properties import ForgeGlobalProperties
from forge.core.guest_readonly_use_case import ForgeGuestReadonlyUseCase
from forge.core.ports import ForgePorts
from forge.webapi.guest_session import guest_session
from forge.webapi.logged_in_session import logged_in_session
from forge.webapi.service_properties import ForgeWebApiProperties
from jupiter.framework.appform.webapi.commands import (
    GuestMutationCommand,
    GuestReadonlyCommand,
    LoggedInMutationCommand,
    LoggedInReadonlyCommand,
)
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

_ResultT = TypeVar("_ResultT", bound=UseCaseResultBase | None)
_GuestMutationT = TypeVar(
    "_GuestMutationT",
    bound=GuestMutationUseCase[
        ForgePorts,
        ForgeGlobalProperties,
        ForgeComponentProperties,
        GuestSession,
        GuestMutationContext,
        UseCaseArgsBase,
        UseCaseResultBase | None,
    ],
)
_GuestReadonlyT = TypeVar(
    "_GuestReadonlyT",
    bound=ForgeGuestReadonlyUseCase[UseCaseArgsBase, UseCaseResultBase | None],
)
_LoggedInMutationT = TypeVar(
    "_LoggedInMutationT",
    bound=LoggedInMutationUseCase[
        ForgePorts,
        ForgeGlobalProperties,
        ForgeComponentProperties,
        LoggedInSession,
        LoggedInMutationContext,
        UseCaseArgsBase,
        UseCaseResultBase | None,
    ],
)
_LoggedInReadonlyT = TypeVar(
    "_LoggedInReadonlyT",
    bound=LoggedInReadonlyUseCase[
        ForgePorts,
        ForgeGlobalProperties,
        ForgeComponentProperties,
        LoggedInSession,
        LoggedInReadonlyContext,
        UseCaseArgsBase,
        UseCaseResultBase | None,
    ],
)


class ForgeGuestMutationCommand(
    GuestMutationCommand[
        _GuestMutationT,
        ForgeGlobalProperties,
        ForgeWebApiProperties,
        GuestSession,
        GuestMutationContext,
        _ResultT,
    ],
    Generic[_GuestMutationT, _ResultT],
):
    """Something that anybody can change."""

    def _build_session(self, request: Request) -> GuestSession:
        return guest_session(request, self._global_properties.version)


class ForgeGuestReadonlyCommand(
    GuestReadonlyCommand[
        _GuestReadonlyT,
        ForgeGlobalProperties,
        ForgeWebApiProperties,
        GuestSession,
        GuestReadonlyContext,
        _ResultT,
    ],
    Generic[_GuestReadonlyT, _ResultT],
):
    """Something that anybody can ask."""

    def _build_session(self, request: Request) -> GuestSession:
        return guest_session(request, self._global_properties.version)


class ForgeLoggedInMutationCommand(
    LoggedInMutationCommand[
        _LoggedInMutationT,
        ForgeGlobalProperties,
        ForgeWebApiProperties,
        LoggedInSession,
        LoggedInMutationContext,
        _ResultT,
    ],
    Generic[_LoggedInMutationT, _ResultT],
):
    """Something that somebody who is signed in can change."""

    def _build_session(self, request: Request) -> LoggedInSession:
        return logged_in_session(request, self._global_properties.version)


class ForgeLoggedInReadonlyCommand(
    LoggedInReadonlyCommand[
        _LoggedInReadonlyT,
        ForgeGlobalProperties,
        ForgeWebApiProperties,
        LoggedInSession,
        LoggedInReadonlyContext,
        _ResultT,
    ],
    Generic[_LoggedInReadonlyT, _ResultT],
):
    """Something that somebody who is signed in can ask."""

    def _build_session(self, request: Request) -> LoggedInSession:
        return logged_in_session(request, self._global_properties.version)
