"""Tests for taking back an invite."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.sub.invite.status import InviteStatus
from octopon.core.users.sub.organisation.sub.invite.use_case.load import (
    LoadInviteArgs,
    LoadInviteUseCase,
)
from octopon.core.users.sub.organisation.sub.invite.use_case.revoke import (
    RevokeInviteArgs,
    RevokeInviteUseCase,
)


async def test_an_owner_takes_an_invite_back_once(world: World) -> None:
    """It stays there to see, and the address can get another one."""
    organisation = await world.create_organisation()
    invite = await world.invite(organisation, EmailAddress("bob@example.com"))
    args = RevokeInviteArgs(organisation_ref_id=organisation, ref_id=invite.ref_id)

    await world.execute(RevokeInviteUseCase, args)

    result = await world.execute(
        LoadInviteUseCase,
        LoadInviteArgs(organisation_ref_id=organisation, ref_id=invite.ref_id),
    )
    assert result.invite.status == InviteStatus.REVOKED
    with pytest.raises(InputValidationError, match="revoked"):
        await world.execute(RevokeInviteUseCase, args)
    await world.invite(organisation, EmailAddress("bob@example.com"))
