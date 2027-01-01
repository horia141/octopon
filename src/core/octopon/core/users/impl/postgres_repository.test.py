"""Tests for the users, in Postgres."""

import pytest
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.root import UserNotFoundError, UserRepository
from octopon.core.users.use_case.close_account import (
    CloseAccountArgs,
    CloseAccountUseCase,
)


@pytest.mark.parametrize("address", ["ada@example.com", "Ada@Example.COM"])
async def test_a_user_is_found_by_their_address(world: World, address: str) -> None:
    """In capitals or not."""
    async with world.uow() as uow:
        user = await uow.get(UserRepository).load_by_email_address(
            EmailAddress(address)
        )

    assert user == await world.user()


async def test_a_closed_account_is_only_found_on_request(world: World) -> None:
    """So nobody signs in to one by mistake."""
    address = EmailAddress("ada@example.com")
    await world.execute(CloseAccountUseCase, CloseAccountArgs())

    async with world.uow() as uow:
        users = uow.get(UserRepository)
        user = await users.load_by_email_address(address, allow_archived=True)
        with pytest.raises(UserNotFoundError):
            await users.load_by_email_address(address)

    assert user.archived


async def test_an_address_that_nobody_has_finds_nobody(world: World) -> None:
    """Part of one is another one."""
    with pytest.raises(UserNotFoundError, match="da@example.com"):
        async with world.uow() as uow:
            await uow.get(UserRepository).load_by_email_address(
                EmailAddress("da@example.com")
            )
