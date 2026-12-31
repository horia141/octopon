"""Tests for making sure that an organisation always has an owner."""

import asyncio

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.service.keep_an_owner import KeepAnOwnerService
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.root import Membership


async def _memberships(
    world: World, organisation: EntityId
) -> dict[EntityId, Membership]:
    """Who is in it, by the user."""
    async with world.uow() as uow:
        found = await uow.get_for(Membership).find_all_generic(
            parent_ref_id=organisation
        )
    return {membership.user_ref_id: membership for membership in found}


async def test_the_only_owner_has_to_stay(world: World) -> None:
    """A member is no help. Neither is an owner of another organisation."""
    bob = await world.sign_up(EmailAddress("bob@example.com"))
    organisation = await world.create_organisation()
    await world.create_organisation(owner=bob)
    await world.add_member(organisation, bob)
    memberships = await _memberships(world, organisation)

    async with world.uow() as uow:
        await KeepAnOwnerService().do_it(uow, memberships[bob])
    with pytest.raises(InputValidationError, match="needs an owner"):
        async with world.uow() as uow:
            await KeepAnOwnerService().do_it(uow, memberships[world.user_ref_id])


async def test_of_two_owners_who_go_at_once_one_has_to_stay(world: World) -> None:
    """Whoever is second sees that the first is gone."""
    bob = await world.sign_up(EmailAddress("bob@example.com"))
    organisation = await world.create_organisation()
    await world.add_member(organisation, bob, OrganisationRole.OWNER)
    memberships = await _memberships(world, organisation)

    async def go(user: EntityId) -> None:
        async with world.uow() as uow:
            await KeepAnOwnerService().do_it(uow, memberships[user])
            # Long enough for the other one to look too, if nothing stopped them.
            await asyncio.sleep(0.2)
            await uow.get_for(Membership).remove(
                world.domain_context(), memberships[user].ref_id
            )

    results = await asyncio.gather(
        go(bob), go(world.user_ref_id), return_exceptions=True
    )

    assert [type(it) for it in results if it is not None] == [InputValidationError]
    assert len(await _memberships(world, organisation)) == 1
