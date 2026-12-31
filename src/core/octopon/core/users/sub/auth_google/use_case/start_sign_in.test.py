"""Tests for going to Google to sign in."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.common.system_url import SystemUrl
from octopon.core.testing.world import AS_GUEST, WITH_GOOGLE_APPLE, MakeWorld, World
from octopon.core.users.sub.auth_google.use_case.start_sign_in import (
    StartGoogleSignInArgs,
    StartGoogleSignInUseCase,
)

_ARGS = StartGoogleSignInArgs(
    ready_url=SystemUrl("https://app.example.com/ready"),
    callback_success_url=SystemUrl("https://app.example.com/success"),
    callback_failure_url=SystemUrl("https://app.example.com/failure"),
)


async def test_says_which_page_of_google_to_go_to(make_world: MakeWorld) -> None:
    """And what to come back with."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        result = await world.execute(StartGoogleSignInUseCase, _ARGS, as_user=AS_GUEST)

    assert result.authorisation_url.the_url.startswith("https://accounts.google.com/")
    assert result.state in result.authorisation_url.the_url


async def test_not_every_instance_has_google(world: World) -> None:
    """Then there is no page to go to."""
    with pytest.raises(InputValidationError, match="Nobody signs in with Google"):
        await world.execute(StartGoogleSignInUseCase, _ARGS, as_user=AS_GUEST)
