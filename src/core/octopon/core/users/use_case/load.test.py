"""Tests for looking at the account of a user."""

from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.use_case.load import LoadUserArgs, LoadUserUseCase


async def test_says_what_closing_it_would_do(world: World) -> None:
    """Which is nothing to an organisation that has another owner."""
    alone = await world.create_organisation("Looms")
    with_a_member = await world.create_organisation("Analytical Engines")
    with_an_owner = await world.create_organisation("Punched Cards")
    bob = await world.sign_up(EmailAddress("bob@example.com"))
    await world.add_member(with_a_member, bob)
    await world.add_member(with_an_owner, bob, OrganisationRole.OWNER)

    result = await world.execute(LoadUserUseCase, LoadUserArgs())

    assert result.user == await world.user()
    assert [it.ref_id for it in result.organisations_that_go] == [alone]
    assert [it.ref_id for it in result.organisations_without_owner] == [with_a_member]
    of_bob = await world.execute(LoadUserUseCase, LoadUserArgs(), as_user=bob)
    assert of_bob.organisations_that_go == []
    assert of_bob.organisations_without_owner == []
