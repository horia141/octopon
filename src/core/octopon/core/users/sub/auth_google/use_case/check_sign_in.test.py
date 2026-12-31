"""Tests for knowing where somebody goes who comes back from Google."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.common.system_url import SystemUrl
from octopon.core.testing.world import AS_GUEST, WITH_GOOGLE_APPLE, MakeWorld
from octopon.core.users.sub.auth_google.use_case.check_sign_in import (
    CheckGoogleSignInArgs,
    CheckGoogleSignInUseCase,
)

_SUCCESS = SystemUrl("https://app.example.com/success")
_FAILURE = SystemUrl("https://app.example.com/failure")


async def test_somebody_goes_where_we_said_when_they_left(
    make_world: MakeWorld,
) -> None:
    """And nowhere if we did not say it."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        _, state = world.google.start_sign_in(_SUCCESS, _SUCCESS, _FAILURE)

        result = await world.execute(
            CheckGoogleSignInUseCase,
            CheckGoogleSignInArgs(state=state),
            as_user=AS_GUEST,
        )
        assert result.callback_success_url == _SUCCESS
        assert result.callback_failure_url == _FAILURE

        with pytest.raises(InputValidationError, match="not started here"):
            await world.execute(
                CheckGoogleSignInUseCase,
                CheckGoogleSignInArgs(state=f"{state}0"),
                as_user=AS_GUEST,
            )
