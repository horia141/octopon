"""Tests for signing in with an email address and a password."""

import pytest
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import (
    AS_GUEST,
    DEFAULT_PASSWORD,
    WITH_GOOGLE_APPLE,
    MakeWorld,
    World,
)
from octopon.core.users.sub.auth_local.password_plain import PasswordPlain
from octopon.core.users.testing.google import google_user_info
from octopon.core.users.use_case.login_local import (
    InvalidLoginCredentialsError,
    LoginLocalArgs,
    LoginLocalResult,
    LoginLocalUseCase,
)


async def _login(
    world: World, email: str, password: str = DEFAULT_PASSWORD
) -> LoginLocalResult:
    return await world.execute(
        LoginLocalUseCase,
        LoginLocalArgs(
            email_address=EmailAddress(email), password=PasswordPlain(password)
        ),
        as_user=AS_GUEST,
    )


@pytest.mark.parametrize("address", ["ada@example.com", "ADA@example.com"])
async def test_the_right_password_signs_the_user_in(world: World, address: str) -> None:
    """With a token for them, however they type their address."""
    result = await _login(world, address)

    token = world.verify_auth_token(result.auth_token_ext)
    assert token.user_ref_id == world.user_ref_id


async def test_a_wrong_password_or_address_is_refused(world: World) -> None:
    """Without saying which of the two was wrong."""
    with pytest.raises(InvalidLoginCredentialsError, match="email or password"):
        await _login(world, "ada@example.com", "a-Wrong-password-9")
    with pytest.raises(InvalidLoginCredentialsError, match="email or password"):
        await _login(world, "nobody@example.com")


async def test_who_signs_in_with_google_has_no_password(make_world: MakeWorld) -> None:
    """It says no more than for a wrong one, as anybody can type an address."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        await world.sign_up_with_google(google_user_info())
        with pytest.raises(InvalidLoginCredentialsError, match="email or password"):
            await _login(world, "bob@example.com")
