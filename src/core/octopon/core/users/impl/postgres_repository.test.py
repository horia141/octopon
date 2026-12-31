"""Tests for the users, in Postgres."""

import pytest
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.root import UserNotFoundError, UserRepository


@pytest.mark.parametrize("address", ["ada@example.com", "Ada@Example.COM"])
async def test_a_user_is_found_by_their_address(world: World, address: str) -> None:
    """In capitals or not."""
    async with world.uow() as uow:
        user = await uow.get(UserRepository).load_by_email_address(
            EmailAddress(address)
        )

    assert user == await world.user()


async def test_an_address_that_nobody_has_finds_nobody(world: World) -> None:
    """Part of one is another one."""
    with pytest.raises(UserNotFoundError, match="da@example.com"):
        async with world.uow() as uow:
            await uow.get(UserRepository).load_by_email_address(
                EmailAddress("da@example.com")
            )
