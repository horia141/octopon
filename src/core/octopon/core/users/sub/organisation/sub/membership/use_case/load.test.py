"""Tests for loading a member of an organisation."""

import pytest
from jupiter.framework.storage.repository import EntityNotFoundError
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.use_case.load import (
    LoadMemberArgs,
    LoadMemberUseCase,
)


async def test_a_member_sees_another_one(world: World) -> None:
    """And whether they are the only owner."""
    organisation = await world.create_organisation()
    bob = await world.sign_up(EmailAddress("bob@example.com"), name="Bob")
    carol = await world.sign_up(EmailAddress("carol@example.com"))
    membership_of_bob = await world.add_member(
        organisation, bob, OrganisationRole.OWNER
    )
    await world.add_member(organisation, carol)

    result = await world.execute(
        LoadMemberUseCase,
        LoadMemberArgs(organisation_ref_id=organisation, ref_id=membership_of_bob),
        as_user=carol,
    )

    assert str(result.member.name) == "Bob"
    assert result.member.role == OrganisationRole.OWNER
    assert not result.is_only_owner


async def test_a_member_of_another_organisation_is_not_there(world: World) -> None:
    """Also for somebody who is in both."""
    organisation = await world.create_organisation()
    another = await world.create_organisation("Looms")
    bob = await world.sign_up(EmailAddress("bob@example.com"))
    membership = await world.add_member(another, bob)

    with pytest.raises(EntityNotFoundError):
        await world.execute(
            LoadMemberUseCase,
            LoadMemberArgs(organisation_ref_id=organisation, ref_id=membership),
        )
