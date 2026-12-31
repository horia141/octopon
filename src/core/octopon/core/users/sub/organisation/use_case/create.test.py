"""Tests for creating an organisation."""

from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.name import OrganisationName
from octopon.core.users.sub.organisation.root import Organisation
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.root import Membership
from octopon.core.users.sub.organisation.use_case.create import (
    CreateOrganisationArgs,
    CreateOrganisationUseCase,
)


async def test_whoever_creates_an_organisation_owns_it(world: World) -> None:
    """And nobody else is in it."""
    result = await world.execute(
        CreateOrganisationUseCase,
        CreateOrganisationArgs(name=OrganisationName("Analytical Engines")),
    )

    organisation = result.new_organisation
    assert organisation.name == OrganisationName("Analytical Engines")
    async with world.uow() as uow:
        assert await uow.get_for(Organisation).find_all() == [organisation]
        [membership] = await uow.get_for(Membership).find_all(organisation.ref_id)
    assert membership.user_ref_id == world.user_ref_id
    assert membership.role == OrganisationRole.OWNER


async def test_a_user_creates_as_many_as_they_like(world: World) -> None:
    """Even with the same name."""
    first = await world.create_organisation("Analytical Engines")
    second = await world.create_organisation("Analytical Engines")

    assert first != second
