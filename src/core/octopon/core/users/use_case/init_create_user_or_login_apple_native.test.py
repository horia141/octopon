"""Tests for signing up or in with Apple, through the phone."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.common.timezone import Timezone
from octopon.core.testing.world import (
    AS_GUEST,
    WITH_GOOGLE_APPLE,
    MakeWorld,
    World,
)
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.use_case.init_create_user_or_login_apple import (
    InitCreateUserOrLoginAppleResult,
)
from octopon.core.users.use_case.init_create_user_or_login_apple_native import (
    InitCreateUserOrLoginAppleNativeArgs,
    InitCreateUserOrLoginAppleNativeUseCase,
)


async def _come_back(world: World) -> InitCreateUserOrLoginAppleResult:
    """Somebody said yes to Apple on their phone."""
    return await world.execute(
        InitCreateUserOrLoginAppleNativeUseCase,
        InitCreateUserOrLoginAppleNativeArgs(
            code=OauthCode("a-code"),
            user_timezone=Timezone("Europe/Bucharest"),
            apple_user_json="{}",
        ),
        as_user=AS_GUEST,
    )


async def test_they_are_signed_in_as_who_apple_says(make_world: MakeWorld) -> None:
    """With a new account the first time, and the same one after that."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        first = await _come_back(world)
        again = await _come_back(world)

        assert world.apple.exchanged == [("a-code", None, "{}")] * 2
        assert first.is_new
        assert first.user.email_address == world.apple.who.email_address
        assert first.user.timezone == Timezone("Europe/Bucharest")
        assert not again.is_new
        assert again.user == first.user
        for result in (first, again):
            token = world.verify_auth_token(result.auth_token_ext)
            assert token.user_ref_id == first.user.ref_id


async def test_not_every_instance_has_apple(world: World) -> None:
    """It says so before it asks Apple anything."""
    with pytest.raises(InputValidationError, match="Nobody signs in with Apple"):
        await _come_back(world)
    assert world.apple.exchanged == []
