"""Tests for finding the invites to an organisation."""

from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.sub.invite.root import INVITE_EXPIRES_IN_DAYS
from octopon.core.users.sub.organisation.sub.invite.status import InviteStatus
from octopon.core.users.sub.organisation.sub.invite.use_case.accept import (
    AcceptInviteArgs,
    AcceptInviteUseCase,
)
from octopon.core.users.sub.organisation.sub.invite.use_case.find import (
    FindInvitesArgs,
    FindInvitesUseCase,
)
from octopon.core.users.sub.organisation.sub.invite.use_case.revoke import (
    RevokeInviteArgs,
    RevokeInviteUseCase,
)
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole


async def test_an_owner_sees_all_invites_and_what_became_of_them(world: World) -> None:
    """The newest first, whoever made them, and none to another organisation."""
    organisation = await world.create_organisation()
    bob = await world.sign_up(EmailAddress("bob@example.com"))
    await world.add_member(organisation, bob, OrganisationRole.OWNER)
    carol = await world.sign_up(EmailAddress("carol@example.com"))
    await world.invite(
        await world.create_organisation("Looms"), EmailAddress("carol@example.com")
    )

    await world.invite(organisation, EmailAddress("late@example.com"))
    world.time.advance(days=INVITE_EXPIRES_IN_DAYS)
    used = await world.invite(organisation, EmailAddress("carol@example.com"))
    await world.execute(
        AcceptInviteUseCase,
        AcceptInviteArgs(external_id=used.external_id),
        as_user=carol,
    )
    revoked = await world.invite(organisation, EmailAddress("no@example.com"))
    await world.execute(
        RevokeInviteUseCase,
        RevokeInviteArgs(organisation_ref_id=organisation, ref_id=revoked.ref_id),
    )
    await world.invite(organisation, EmailAddress("new@example.com"), as_user=bob)

    result = await world.execute(
        FindInvitesUseCase, FindInvitesArgs(organisation_ref_id=organisation)
    )

    assert [(str(it.email_address), it.status) for it in result.invites] == [
        ("new@example.com", InviteStatus.PENDING),
        ("no@example.com", InviteStatus.REVOKED),
        ("carol@example.com", InviteStatus.USED),
        ("late@example.com", InviteStatus.EXPIRED),
    ]
