"""Tests for leaving an organisation."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.root import OrganisationNotFoundError
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.use_case.leave import (
    LeaveOrganisationArgs,
    LeaveOrganisationUseCase,
)


@pytest.mark.parametrize("role", list(OrganisationRole))
async def test_who_leaves_is_not_in_it_anymore(
    world: World, role: OrganisationRole
) -> None:
    """An owner can go while there is another one."""
    organisation = await world.create_organisation()
    bob = await world.sign_up(EmailAddress("bob@example.com"))
    await world.add_member(organisation, bob, role)
    args = LeaveOrganisationArgs(organisation_ref_id=organisation)

    await world.execute(LeaveOrganisationUseCase, args, as_user=bob)

    with pytest.raises(OrganisationNotFoundError):
        await world.execute(LeaveOrganisationUseCase, args, as_user=bob)
    with pytest.raises(InputValidationError, match="needs an owner"):
        await world.execute(LeaveOrganisationUseCase, args)
