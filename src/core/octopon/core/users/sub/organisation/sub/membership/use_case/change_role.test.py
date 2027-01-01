"""Tests for changing what a member may do."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.summary import MemberSummary
from octopon.core.users.sub.organisation.sub.membership.use_case.change_role import (
    ChangeMemberRoleArgs,
    ChangeMemberRoleUseCase,
)
from octopon.core.users.sub.organisation.sub.membership.use_case.find import (
    FindMembersArgs,
    FindMembersUseCase,
)


async def _members(
    world: World, organisation: EntityId
) -> dict[EntityId, MemberSummary]:
    """Who is in it, by the user."""
    result = await world.execute(
        FindMembersUseCase, FindMembersArgs(organisation_ref_id=organisation)
    )
    return {member.user_ref_id: member for member in result.members}


async def test_a_member_becomes_an_owner_and_the_first_one_a_member(
    world: World,
) -> None:
    """In this order, as there has to be one."""
    organisation = await world.create_organisation()
    bob = await world.sign_up(EmailAddress("bob@example.com"))
    membership_of_bob = await world.add_member(organisation, bob)
    membership_of_ada = (await _members(world, organisation))[world.user_ref_id].ref_id

    async def change(membership: EntityId, role: OrganisationRole) -> None:
        await world.execute(
            ChangeMemberRoleUseCase,
            ChangeMemberRoleArgs(
                organisation_ref_id=organisation, ref_id=membership, role=role
            ),
        )

    with pytest.raises(InputValidationError, match="needs an owner"):
        await change(membership_of_ada, OrganisationRole.MEMBER)
    await change(membership_of_bob, OrganisationRole.OWNER)
    await change(membership_of_ada, OrganisationRole.MEMBER)

    members = await _members(world, organisation)
    assert members[bob].role == OrganisationRole.OWNER
    assert members[world.user_ref_id].role == OrganisationRole.MEMBER
