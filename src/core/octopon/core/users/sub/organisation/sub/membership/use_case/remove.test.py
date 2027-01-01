"""Tests for removing somebody from an organisation."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.sub.membership.summary import MemberSummary
from octopon.core.users.sub.organisation.sub.membership.use_case.find import (
    FindMembersArgs,
    FindMembersUseCase,
)
from octopon.core.users.sub.organisation.sub.membership.use_case.remove import (
    RemoveMemberArgs,
    RemoveMemberUseCase,
)


async def _members(
    world: World, organisation: EntityId
) -> dict[EntityId, MemberSummary]:
    """Who is in it, by the user."""
    result = await world.execute(
        FindMembersUseCase, FindMembersArgs(organisation_ref_id=organisation)
    )
    return {member.user_ref_id: member for member in result.members}


async def test_an_owner_removes_a_member(world: World) -> None:
    """Who can be put in again later."""
    organisation = await world.create_organisation()
    bob = await world.sign_up(EmailAddress("bob@example.com"))
    membership = await world.add_member(organisation, bob)

    await world.execute(
        RemoveMemberUseCase,
        RemoveMemberArgs(organisation_ref_id=organisation, ref_id=membership),
    )

    assert bob not in await _members(world, organisation)
    await world.add_member(organisation, bob)
    assert bob in await _members(world, organisation)


async def test_the_only_owner_is_not_removed(world: World) -> None:
    """Not by themselves either."""
    organisation = await world.create_organisation()
    membership = (await _members(world, organisation))[world.user_ref_id].ref_id

    with pytest.raises(InputValidationError, match="needs an owner"):
        await world.execute(
            RemoveMemberUseCase,
            RemoveMemberArgs(organisation_ref_id=organisation, ref_id=membership),
        )

    assert world.user_ref_id in await _members(world, organisation)
