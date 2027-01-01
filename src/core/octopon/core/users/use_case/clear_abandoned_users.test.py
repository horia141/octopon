"""Tests for deleting the accounts whose email address was never verified."""

import dataclasses
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.storage.repository import DomainUnitOfWork
from octopon.core.archival_reason import OctoponArchivalReason
from octopon.core.backend_blend import OctoponEmailVerificationStrategy
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.config import make_global_properties
from octopon.core.testing.world import WITH_GOOGLE_APPLE, MakeWorld, World
from octopon.core.users.root import User, UserAlreadyExistsButIsArchivedError
from octopon.core.users.service.close_user_account import CloseUserAccountService
from octopon.core.users.sub.email_verification.use_case.create import (
    CreateEmailVerificationAttemptArgs,
    CreateEmailVerificationAttemptUseCase,
)
from octopon.core.users.sub.email_verification.use_case.verify import (
    VerifyEmailVerificationAttemptArgs,
    VerifyEmailVerificationAttemptUseCase,
)
from octopon.core.users.testing.apple import apple_user_info
from octopon.core.users.testing.google import google_user_info
from octopon.core.users.use_case.clear_abandoned_users import (
    ClearAbandonedUsersArgs,
    ClearAbandonedUsersUseCase,
)
from octopon.core.users.use_case.close_account import (
    CloseAccountArgs,
    CloseAccountUseCase,
)

_VERIFYING = make_global_properties(
    email_verification_strategy=OctoponEmailVerificationStrategy.VERIFY
)
_BOB = EmailAddress("bob@example.com")
_CAROL = EmailAddress("carol@example.com")


async def _clear(world: World) -> None:
    await world.execute(ClearAbandonedUsersUseCase, ClearAbandonedUsersArgs())


async def _users(world: World) -> set[EntityId]:
    """Everybody there is, closed accounts too."""
    async with world.uow() as uow:
        users = await uow.get_for(User).find_all(allow_archived=True)
    return {user.ref_id for user in users}


async def test_who_did_not_verify_their_address_in_7_days_is_deleted(
    make_world: MakeWorld,
) -> None:
    """Not a minute earlier, and nobody who did verify it, however long ago."""
    async with make_world(global_properties=_VERIFYING) as world:
        everybody_else = await _users(world)
        bob = await world.sign_up(_BOB, verify=False)

        world.time.advance(days=7, minutes=-1)
        await _clear(world)
        assert await _users(world) == {*everybody_else, bob}

        world.time.advance(minutes=1)
        await _clear(world)
        assert await _users(world) == everybody_else


async def test_the_address_can_sign_up_again(make_world: MakeWorld) -> None:
    """As if nobody ever had."""
    async with make_world(global_properties=_VERIFYING) as world:
        bob = await world.sign_up(_BOB, verify=False)
        world.time.advance(days=7)
        await _clear(world)

        assert await world.sign_up(_BOB) != bob


async def test_so_is_who_came_from_google(make_world: MakeWorld) -> None:
    """If Google did not verify their address either. They can come back as somebody new."""
    verifying = dataclasses.replace(
        _VERIFYING, auth_provider=WITH_GOOGLE_APPLE.auth_provider
    )
    async with make_world(global_properties=verifying) as world:
        who = google_user_info(verified=False)
        bob = await world.sign_up_with_google(who)
        world.time.advance(days=7)

        await _clear(world)

        assert bob not in await _users(world)
        assert await world.sign_up_with_google(who) != bob


async def test_a_closed_account_stays_closed(make_world: MakeWorld) -> None:
    """Its address cannot sign up again, verified or not."""
    async with make_world(global_properties=_VERIFYING) as world:
        bob = await world.sign_up(_BOB, verify=False)
        async with world.uow() as uow:
            await CloseUserAccountService().do_it(
                world.domain_context(), uow, bob, OctoponArchivalReason.ADMIN
            )
        world.time.advance(days=7)

        await _clear(world)

        with pytest.raises(UserAlreadyExistsButIsArchivedError):
            await world.sign_up(_BOB)


async def test_an_admin_is_not_deleted(make_world: MakeWorld) -> None:
    """The first user is one, before they verify their address."""
    async with make_world(bare=True, global_properties=_VERIFYING) as world:
        first = await world.sign_up(_BOB, verify=False)
        await world.sign_up(_CAROL, verify=False)
        world.time.advance(days=7)

        await _clear(world)

        assert await _users(world) == {first}


async def test_one_who_cannot_be_deleted_does_not_keep_the_others(
    make_world: MakeWorld, caplog: pytest.LogCaptureFixture
) -> None:
    """The log says why. Here it is a membership, which needs a verified address."""
    async with make_world(global_properties=_VERIFYING) as world:
        organisation = await world.create_organisation()
        bob = await world.sign_up(_BOB, verify=False)
        carol = await world.sign_up(_CAROL, verify=False)
        await world.add_member(organisation, bob)
        world.time.advance(days=7)

        await _clear(world)

        left = await _users(world)
        assert bob in left
        assert carol not in left
        assert f"Could not delete the user {bob}" in caplog.text


async def test_who_verifies_their_address_meanwhile_is_kept(
    make_world: MakeWorld, monkeypatch: pytest.MonkeyPatch
) -> None:
    """After it was seen who is to be deleted, and before they are."""
    async with make_world(global_properties=_VERIFYING) as world:
        bob = await world.sign_up(_BOB, verify=False)
        # The code is good for less than what is left.
        world.time.advance(days=7, minutes=-1)
        await world.execute(
            CreateEmailVerificationAttemptUseCase,
            CreateEmailVerificationAttemptArgs(),
            as_user=bob,
        )
        world.time.advance(minutes=1)

        async def verify() -> None:
            await world.execute(
                VerifyEmailVerificationAttemptUseCase,
                VerifyEmailVerificationAttemptArgs(
                    code=world.email_sender.last_code_to(_BOB)
                ),
                as_user=bob,
            )

        _after_the_next_unit_of_work(world, monkeypatch, verify)
        await _clear(world)

        async with world.uow() as uow:
            assert (await uow.get_for(User).load_by_id(bob)).verified


def _after_the_next_unit_of_work(
    world: World,
    monkeypatch: pytest.MonkeyPatch,
    happens: Callable[[], Awaitable[None]],
) -> None:
    """Has this happen right after the next thing that anybody does in the world."""
    engine = world.ports.domain_storage_engine

    @asynccontextmanager
    async def get_unit_of_work() -> AsyncIterator[DomainUnitOfWork]:
        monkeypatch.undo()
        async with engine.get_unit_of_work() as uow:
            yield uow
        await happens()

    monkeypatch.setattr(engine, "get_unit_of_work", get_unit_of_work)


async def _closed_while_apple_was_down(world: World) -> EntityId:
    bob = await world.sign_up_with_apple(apple_user_info())
    world.apple.is_down = True
    await world.execute(CloseAccountUseCase, CloseAccountArgs(), as_user=bob)
    assert world.apple.revoked == []
    return bob


async def test_what_apple_did_not_take_back_is_tried_again_until_it_does(
    make_world: MakeWorld,
) -> None:
    """After that there is nothing left to give. The account stays closed."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await _closed_while_apple_was_down(world)

        world.time.advance(days=1)
        await _clear(world)
        assert world.apple.revoked == []

        world.apple.is_down = False
        for _ in range(2):
            world.time.advance(days=1)
            await _clear(world)
        assert world.apple.revoked == ["refresh-1"]
        assert bob in await _users(world)


async def test_not_for_more_than_30_days(make_world: MakeWorld) -> None:
    """If it did not work by then, it is not going to."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        await _closed_while_apple_was_down(world)
        world.apple.is_down = False

        world.time.advance(days=30)
        await _clear(world)
        assert world.apple.revoked == []

        world.time.advance(minutes=-1)
        await _clear(world)
        assert world.apple.revoked == ["refresh-1"]


async def test_who_did_not_close_their_account_keeps_what_they_have(
    make_world: MakeWorld,
) -> None:
    """At Apple too."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        await world.sign_up_with_apple(apple_user_info())

        await _clear(world)

        assert world.apple.revoked == []
