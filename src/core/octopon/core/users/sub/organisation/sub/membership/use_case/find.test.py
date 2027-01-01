"""Tests for finding who is in an organisation."""

from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.use_case.find import (
    FindMembersArgs,
    FindMembersUseCase,
)


async def test_a_member_sees_who_else_is_there(world: World) -> None:
    """By name, and nobody who is not."""
    organisation = await world.create_organisation()
    bob = await world.sign_up(EmailAddress("bob@example.com"), name="bob")
    another_ada = await world.sign_up(EmailAddress("ada2@example.com"), name="Ada")
    await world.sign_up(EmailAddress("carol@example.com"), name="Carol")
    await world.add_member(organisation, bob)
    await world.add_member(organisation, another_ada)

    result = await world.execute(
        FindMembersUseCase,
        FindMembersArgs(organisation_ref_id=organisation),
        as_user=bob,
    )

    assert [(str(it.name), it.user_ref_id, it.role) for it in result.members] == [
        ("Ada", world.user_ref_id, OrganisationRole.OWNER),
        ("Ada", another_ada, OrganisationRole.MEMBER),
        ("bob", bob, OrganisationRole.MEMBER),
    ]
