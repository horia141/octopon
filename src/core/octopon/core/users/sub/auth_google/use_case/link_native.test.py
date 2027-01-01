"""Tests for connecting an account at Google to one that is there, through the phone."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.testing.world import WITH_GOOGLE_APPLE, MakeWorld, World
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.sub.auth_google.use_case.link_native import (
    LinkGoogleNativeArgs,
    LinkGoogleNativeUseCase,
)


async def _link(world: World) -> None:
    """The world's user said yes to Google on their phone."""
    await world.execute(
        LinkGoogleNativeUseCase, LinkGoogleNativeArgs(code=OauthCode("a-code"))
    )


async def test_they_can_sign_in_with_it_then(make_world: MakeWorld) -> None:
    """With the account that Google says is theirs."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        await _link(world)

        assert world.google.exchanged == [("a-code", None)]
        assert await world.sign_up_with_google(world.google.who) == world.user_ref_id


async def test_not_every_instance_has_google(world: World) -> None:
    """Then there is nothing to connect."""
    with pytest.raises(InputValidationError, match="Nobody signs in with Google"):
        await _link(world)
