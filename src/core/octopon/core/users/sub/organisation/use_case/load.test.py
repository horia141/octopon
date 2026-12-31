"""Tests for loading an organisation."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.name import OrganisationName
from octopon.core.users.sub.organisation.root import OrganisationNotFoundError
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.use_case.load import (
    LoadOrganisationArgs,
    LoadOrganisationUseCase,
)


async def test_a_member_sees_the_organisation_and_their_role(world: World) -> None:
    """Each their own."""
    bob = await world.sign_up(EmailAddress("bob@example.com"))
    organisation = await world.create_organisation("Analytical Engines")
    await world.add_member(organisation, bob)
    args = LoadOrganisationArgs(organisation_ref_id=organisation)

    for_ada = await world.execute(LoadOrganisationUseCase, args)
    for_bob = await world.execute(LoadOrganisationUseCase, args, as_user=bob)

    assert for_ada.organisation.name == OrganisationName("Analytical Engines")
    assert for_ada.role == OrganisationRole.OWNER
    assert for_bob.organisation == for_ada.organisation
    assert for_bob.role == OrganisationRole.MEMBER


async def test_nobody_else_can_tell_that_it_exists(world: World) -> None:
    """What they get is the same as for one that does not."""
    bob = await world.sign_up(EmailAddress("bob@example.com"))
    organisation = await world.create_organisation()

    answers = []
    for ref_id in (organisation, EntityId("77")):
        with pytest.raises(OrganisationNotFoundError) as error:
            await world.execute(
                LoadOrganisationUseCase,
                LoadOrganisationArgs(organisation_ref_id=ref_id),
                as_user=bob,
            )
        answers.append(str(error.value).replace(str(ref_id), "…"))
    assert answers[0] == answers[1]
