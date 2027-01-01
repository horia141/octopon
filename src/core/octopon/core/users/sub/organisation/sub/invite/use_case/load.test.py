"""Tests for loading an invite to an organisation."""

import pytest
from jupiter.framework.storage.repository import EntityNotFoundError
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.sub.invite.use_case.load import (
    LoadInviteArgs,
    LoadInviteUseCase,
)


async def test_an_owner_sees_an_invite_of_their_organisation_only(world: World) -> None:
    """One to another organisation is not there, even if they own that one too."""
    organisation = await world.create_organisation()
    another = await world.create_organisation("Looms")
    invite = await world.invite(organisation, EmailAddress("bob@example.com"))

    result = await world.execute(
        LoadInviteUseCase,
        LoadInviteArgs(organisation_ref_id=organisation, ref_id=invite.ref_id),
    )

    assert result.invite == invite
    with pytest.raises(EntityNotFoundError):
        await world.execute(
            LoadInviteUseCase,
            LoadInviteArgs(organisation_ref_id=another, ref_id=invite.ref_id),
        )
