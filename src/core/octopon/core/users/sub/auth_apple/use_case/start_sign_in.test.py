"""Tests for going to Apple to sign in."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.common.system_url import SystemUrl
from octopon.core.testing.world import AS_GUEST, WITH_GOOGLE_APPLE, MakeWorld, World
from octopon.core.users.sub.auth_apple.use_case.start_sign_in import (
    StartAppleSignInArgs,
    StartAppleSignInUseCase,
)

_ARGS = StartAppleSignInArgs(
    ready_url=SystemUrl("https://app.example.com/ready"),
    callback_success_url=SystemUrl("https://app.example.com/success"),
    callback_failure_url=SystemUrl("https://app.example.com/failure"),
)


async def test_says_which_page_of_apple_to_go_to(make_world: MakeWorld) -> None:
    """And what to come back with."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        result = await world.execute(StartAppleSignInUseCase, _ARGS, as_user=AS_GUEST)

    assert result.authorisation_url.the_url.startswith("https://appleid.apple.com/")
    assert result.state in result.authorisation_url.the_url


async def test_not_every_instance_has_apple(world: World) -> None:
    """Then there is no page to go to."""
    with pytest.raises(InputValidationError, match="Nobody signs in with Apple"):
        await world.execute(StartAppleSignInUseCase, _ARGS, as_user=AS_GUEST)
