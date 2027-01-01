"""Tests for the users, in Postgres."""

import asyncio
from typing import Any

import pytest
from jupiter.framework.update_action import UpdateAction
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.timezone import Timezone
from octopon.core.testing.world import MakeWorld, World
from octopon.core.users.name import UserName
from octopon.core.users.root import User, UserNotFoundError, UserRepository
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


async def test_what_two_change_about_a_user_at_once_is_all_kept(world: World) -> None:
    """The second one starts from what the first one made of them."""

    async def change(**changes: UpdateAction[Any]) -> None:
        async with world.uow() as uow:
            user = await uow.get(UserRepository).load_to_change(world.user_ref_id)
            # Long enough for the other one to load them too, if they could.
            await asyncio.sleep(0.2)
            await uow.get_for(User).save(
                user.update(
                    world.domain_context(),
                    name=changes.get("name", UpdateAction.do_nothing()),
                    timezone=changes.get("timezone", UpdateAction.do_nothing()),
                )
            )

    await asyncio.gather(
        change(name=UpdateAction.change_to(UserName("Countess"))),
        change(timezone=UpdateAction.change_to(Timezone("Europe/Bucharest"))),
    )

    user = await world.user()
    assert user.name == UserName("Countess")
    assert user.timezone == Timezone("Europe/Bucharest")


async def test_a_closed_account_cannot_be_changed(world: World) -> None:
    """It is not found."""
    await world.execute(CloseAccountUseCase, CloseAccountArgs())

    with pytest.raises(UserNotFoundError):
        async with world.uow() as uow:
            await uow.get(UserRepository).load_to_change(world.user_ref_id)


async def test_knows_whether_anybody_signed_up(
    world: World, make_world: MakeWorld
) -> None:
    """On an instance that nobody has used, nobody did."""
    async with world.uow() as uow:
        assert await uow.get(UserRepository).has_any()
    async with make_world(bare=True) as bare, bare.uow() as uow:
        assert not await uow.get(UserRepository).has_any()
