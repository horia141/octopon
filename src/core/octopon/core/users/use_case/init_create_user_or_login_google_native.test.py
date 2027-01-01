"""Tests for signing up or in with Google, through the phone."""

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
from octopon.core.users.use_case.init_create_user_or_login_google import (
    InitCreateUserOrLoginGoogleResult,
)
from octopon.core.users.use_case.init_create_user_or_login_google_native import (
    InitCreateUserOrLoginGoogleNativeArgs,
    InitCreateUserOrLoginGoogleNativeUseCase,
)


async def _come_back(world: World) -> InitCreateUserOrLoginGoogleResult:
    """Somebody said yes to Google on their phone."""
    return await world.execute(
        InitCreateUserOrLoginGoogleNativeUseCase,
        InitCreateUserOrLoginGoogleNativeArgs(
            code=OauthCode("a-code"),
            user_timezone=Timezone("Europe/Bucharest"),
        ),
        as_user=AS_GUEST,
    )


async def test_they_are_signed_in_as_who_google_says(make_world: MakeWorld) -> None:
    """With a new account the first time, and the same one after that."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        first = await _come_back(world)
        again = await _come_back(world)

        assert world.google.exchanged == [("a-code", None)] * 2
        assert first.is_new
        assert first.user.email_address == world.google.who.email_address
        assert first.user.timezone == Timezone("Europe/Bucharest")
        assert not again.is_new
        assert again.user == first.user
        for result in (first, again):
            token = world.verify_auth_token(result.auth_token_ext)
            assert token.user_ref_id == first.user.ref_id


async def test_not_every_instance_has_google(world: World) -> None:
    """It says so before it asks Google anything."""
    with pytest.raises(InputValidationError, match="Nobody signs in with Google"):
        await _come_back(world)
    assert world.google.exchanged == []
