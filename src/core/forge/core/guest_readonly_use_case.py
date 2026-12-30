"""What anybody can ask, without changing anything."""

import abc
from typing import Generic, TypeVar

from forge.core.component_properties import ForgeComponentProperties
from forge.core.global_properties import ForgeGlobalProperties
from forge.core.ports import ForgePorts
from jupiter.framework.auth.auth_token import AuthToken
from jupiter.framework.use_case import (
    GuestReadonlyContext,
    GuestReadonlyUseCase,
    GuestSession,
)
from jupiter.framework.use_case_io import UseCaseArgsBase, UseCaseResultBase

_ArgsT = TypeVar("_ArgsT", bound=UseCaseArgsBase)
_ResultT = TypeVar("_ResultT", bound=UseCaseResultBase | None)


class ForgeGuestReadonlyUseCase(
    GuestReadonlyUseCase[
        ForgePorts,
        ForgeGlobalProperties,
        ForgeComponentProperties,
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
