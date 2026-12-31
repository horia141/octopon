"""Tests for somebody closing their account."""

import pytest
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import (
    DEFAULT_EMAIL_ADDRESS,
    DEFAULT_PASSWORD,
    World,
)
from octopon.core.users.root import (
    UserAlreadyExistsButIsArchivedError,
    UserNotFoundError,
)
from octopon.core.users.sub.auth_local.password_plain import PasswordPlain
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
