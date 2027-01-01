"""Tests for adding a password to an account that has none."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import AS_GUEST, WITH_GOOGLE_APPLE, MakeWorld, World
from octopon.core.users.sub.auth_local.password_new_plain import PasswordNewPlain
from octopon.core.users.sub.auth_local.password_plain import PasswordPlain
from octopon.core.users.sub.auth_local.use_case.add import (
    AddLocalAuthArgs,
    AddLocalAuthUseCase,
)
from octopon.core.users.sub.auth_local.use_case.reset_password import (
    ResetPasswordArgs,
    ResetPasswordUseCase,
)
from octopon.core.users.testing.google import google_user_info
from octopon.core.users.use_case.login_local import LoginLocalArgs, LoginLocalUseCase

_BOB = EmailAddress("bob@example.com")
_NEW = "battery-staple-42"
_ARGS = AddLocalAuthArgs(
    new_password=PasswordNewPlain(_NEW), new_password_repeat=PasswordNewPlain(_NEW)
)


async def test_they_can_sign_in_with_it_then(make_world: MakeWorld) -> None:
    """And reset it, with the recovery token that they get."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await world.sign_up_with_google(google_user_info())

        result = await world.execute(AddLocalAuthUseCase, _ARGS, as_user=bob)

        login = await world.execute(
            LoginLocalUseCase,
            LoginLocalArgs(email_address=_BOB, password=PasswordPlain(_NEW)),
            as_user=AS_GUEST,
        )
        assert world.verify_auth_token(login.auth_token_ext).user_ref_id == bob
        await world.execute(
            ResetPasswordUseCase,
            ResetPasswordArgs(
                email_address=_BOB,
                recovery_token=result.new_recovery_token,
                new_password=PasswordNewPlain(_NEW),
                new_password_repeat=PasswordNewPlain(_NEW),
            ),
            as_user=AS_GUEST,
        )


async def test_there_is_only_one(world: World) -> None:
    """Whoever has one changes it, which takes the one they have."""
    with pytest.raises(InputValidationError, match="have a password already"):
        await world.execute(AddLocalAuthUseCase, _ARGS)
