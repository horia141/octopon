"""Tests for finding the user a guest call acts for."""

import pytest
from jupiter.framework.auth.auth_token import AuthToken, InvalidAuthTokenError
from octopon.core.config import OctoponGuestMutationContext
from octopon.core.testing.world import World
from octopon.core.users.service.load_session_user import LoadSessionUserService


def _context(world: World, token: AuthToken | None) -> OctoponGuestMutationContext:
    return OctoponGuestMutationContext(
        auth_token=token, domain_context=world.domain_context()
    )


async def test_it_is_the_user_of_the_session(world: World) -> None:
    """Whom the token names."""
    token = world.verify_auth_token(world.auth_token_ext())
    async with world.uow() as uow:
        user = await LoadSessionUserService().do_it(uow, _context(world, token))

    assert user == await world.user()


async def test_a_call_without_a_session_is_refused(world: World) -> None:
    """As a call with a bad token would be: the user signs in again."""
    async with world.uow() as uow:
        with pytest.raises(InvalidAuthTokenError, match="Sign in"):
            await LoadSessionUserService().do_it(uow, _context(world, None))
