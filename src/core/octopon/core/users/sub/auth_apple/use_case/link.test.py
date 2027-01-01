"""Tests for connecting an account at Apple to one that is there."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.common.system_url import SystemUrl
from octopon.core.testing.world import WITH_GOOGLE_APPLE, MakeWorld, World
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.sub.auth_apple.use_case.link import (
    LinkAppleArgs,
    LinkAppleUseCase,
)

_READY = SystemUrl("https://app.example.com/ready")


async def _link(world: World) -> None:
    """The world's user said yes at Apple."""
    await world.execute(
        LinkAppleUseCase, LinkAppleArgs(code=OauthCode("a-code"), ready_url=_READY)
    )


async def test_they_can_sign_in_with_it_then(make_world: MakeWorld) -> None:
    """With the account that Apple says is theirs."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        await _link(world)

        assert world.apple.exchanged == [("a-code", _READY, None)]
        assert await world.sign_up_with_apple(world.apple.who) == world.user_ref_id


async def test_not_every_instance_has_apple(world: World) -> None:
    """Then there is nothing to connect."""
    with pytest.raises(InputValidationError, match="Nobody signs in with Apple"):
        await _link(world)
