"""Tests for the use cases that anybody can ask, without changing anything."""

from unittest.mock import Mock

import pytest
from forge.core.component_properties import ForgeComponentProperties
from forge.core.guest_readonly_use_case import ForgeGuestReadonlyUseCase
from forge.core.testing.global_properties import make_global_properties
from jupiter.framework.auth.auth_token_ext import AuthTokenExt
from jupiter.framework.auth.auth_token_stamper import AuthTokenStamper
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.trace_id import TraceId
from jupiter.framework.time_provider import TimeProvider
from jupiter.framework.use_case import GuestReadonlyContext, GuestSession
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)

_STAMPER = AuthTokenStamper("a secret that is long enough for a test", TimeProvider())
_USER = EntityId("7")


@use_case_args
class _WhoArgs(UseCaseArgsBase):
    """Nothing."""


@use_case_result
class _WhoResult(UseCaseResultBase):
    """Who asked."""

    user_ref_id: EntityId | None


class _WhoUseCase(ForgeGuestReadonlyUseCase[_WhoArgs, _WhoResult]):
    """Say who asks."""

    async def _execute(
        self, context: GuestReadonlyContext, args: _WhoArgs
    ) -> _WhoResult:
        token = context.auth_token
        return _WhoResult(None if token is None else token.user_ref_id)


@pytest.mark.parametrize("user", [None, _USER])
async def test_knows_who_asks(user: EntityId | None) -> None:
    """Somebody who is signed in, or anybody."""
    use_case = _WhoUseCase(
        ports=Mock(),
        global_properties=make_global_properties(),
        time_provider=TimeProvider(),
        realm_codec_registry=Mock(),
        concept_registry=Mock(),
        invocation_reader=Mock(),
        auth_token_stamper=_STAMPER,
    )
    token: AuthTokenExt | None = None
    if user is not None:
        token = _STAMPER.stamp_for_general_long(user).to_ext()
    _, result = await use_case.execute(
        GuestSession(ForgeComponentProperties("test", "1"), TraceId.new(), token),
        _WhoArgs(),
    )
    assert result.user_ref_id == user
