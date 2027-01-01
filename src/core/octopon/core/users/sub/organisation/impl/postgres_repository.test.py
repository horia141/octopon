"""Tests for the organisations and invites, in Postgres."""

import asyncio

import pytest
from octopon.core.archival_reason import OctoponArchivalReason
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.root import OrganisationRepository
from octopon.core.users.sub.organisation.sub.invite.external_id import InviteExternalId
from octopon.core.users.sub.organisation.sub.invite.root import (
    Invite,
    InviteNotFoundError,
    InviteRepository,
)


async def test_who_locks_an_organisation_makes_others_wait(world: World) -> None:
    """Until they are done. Another organisation is not held up."""
    organisation = await world.create_organisation()
    another = await world.create_organisation("Looms")
    happened: list[str] = []

    async def lock_too() -> None:
        async with world.uow() as uow:
            await uow.get(OrganisationRepository).lock(organisation)
            happened.append("second")

    async with world.uow() as uow:
        await uow.get(OrganisationRepository).lock(organisation)
        waiting = asyncio.create_task(lock_too())
        async with world.uow() as uow_of_another:
            await uow_of_another.get(OrganisationRepository).lock(another)
        await asyncio.sleep(0.2)
        happened.append("first")
    await waiting

    assert happened == ["first", "second"]


async def test_an_invite_is_found_by_its_link(world: World) -> None:
    """Also one that was revoked, to be able to say so."""
    organisation = await world.create_organisation()
    new = await world.invite(organisation, EmailAddress("bob@example.com"))

    async with world.uow() as uow:
        invite = await uow.get(InviteRepository).load_by_external_id(new.external_id)
        await uow.get_for(Invite).save(
            invite.mark_archived(world.domain_context(), OctoponArchivalReason.USER)
        )
        revoked = await uow.get(InviteRepository).load_by_external_id(new.external_id)

    assert invite.ref_id == new.ref_id
    assert revoked.archived


async def test_a_link_of_nothing_finds_nothing(world: World) -> None:
    """It says no more than that."""
    with pytest.raises(InviteNotFoundError, match="This invite does not exist"):
        async with world.uow() as uow:
            await uow.get(InviteRepository).load_by_external_id(
                InviteExternalId.new_external_id()
            )
