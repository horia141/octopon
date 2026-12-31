"""Tests for somebody closing their account."""

import pytest
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import (
    DEFAULT_EMAIL_ADDRESS,
    DEFAULT_PASSWORD,
    WITH_GOOGLE_APPLE,
    MakeWorld,
    World,
)
from octopon.core.users.root import (
    UserAlreadyExistsButIsArchivedError,
    UserNotFoundError,
)
from octopon.core.users.sub.auth_local.password_plain import PasswordPlain
from octopon.core.users.testing.apple import apple_user_info
from octopon.core.users.use_case.close_account import (
    CloseAccountArgs,
    CloseAccountUseCase,
)
from octopon.core.users.use_case.load_top_level_info import (
    LoadTopLevelInfoArgs,
    LoadTopLevelInfoUseCase,
)
from octopon.core.users.use_case.login_local import (
    InvalidLoginCredentialsError,
    LoginLocalArgs,
    LoginLocalUseCase,
)


async def test_whoever_closed_their_account_cannot_come_back(world: World) -> None:
    """Not with the session they had, nor by signing in, nor with a new account."""
    await world.sign_up(EmailAddress("bob@example.com"))

    await world.execute(CloseAccountUseCase, CloseAccountArgs())

    info = await world.execute(LoadTopLevelInfoUseCase, LoadTopLevelInfoArgs())
    assert info.user is None
    with pytest.raises(UserNotFoundError):
        await world.execute(CloseAccountUseCase, CloseAccountArgs())
    with pytest.raises(InvalidLoginCredentialsError):
        await world.execute(
            LoginLocalUseCase,
            LoginLocalArgs(
                email_address=DEFAULT_EMAIL_ADDRESS,
                password=PasswordPlain(DEFAULT_PASSWORD),
            ),
        )
    with pytest.raises(UserAlreadyExistsButIsArchivedError):
        await world.sign_up(EmailAddress("Ada@Example.com"))


@pytest.mark.parametrize("is_down", [False, True])
async def test_what_we_have_from_apple_is_given_back(
    make_world: MakeWorld, is_down: bool
) -> None:
    """Whether Apple takes it or not, the account is closed."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await world.sign_up_with_apple(apple_user_info())
        world.apple.is_down = is_down

        await world.execute(CloseAccountUseCase, CloseAccountArgs(), as_user=bob)

        assert world.apple.revoked == ([] if is_down else ["refresh-1"])
        with pytest.raises(UserAlreadyExistsButIsArchivedError):
            await world.sign_up_with_apple(apple_user_info())
