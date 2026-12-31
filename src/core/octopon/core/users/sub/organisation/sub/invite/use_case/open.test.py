"""Tests for opening the link of an invite."""

import pytest
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import AS_GUEST, DEFAULT_EMAIL_ADDRESS, World
from octopon.core.users.name import UserName
from octopon.core.users.sub.organisation.name import OrganisationName
from octopon.core.users.sub.organisation.sub.invite.external_id import InviteExternalId
from octopon.core.users.sub.organisation.sub.invite.note import InviteNote
from octopon.core.users.sub.organisation.sub.invite.root import (
    INVITE_EXPIRES_IN_DAYS,
    InviteNotFoundError,
)
from octopon.core.users.sub.organisation.sub.invite.status import InviteStatus
from octopon.core.users.sub.organisation.sub.invite.use_case.open import (
    OpenInviteArgs,
    OpenInviteResult,
    OpenInviteUseCase,
)
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.use_case.close_account import (
    CloseAccountArgs,
    CloseAccountUseCase,
)


async def test_whoever_has_the_link_sees_who_invites_to_what(world: World) -> None:
    """Without an account, and once it cannot be used anymore too."""
    organisation = await world.create_organisation("Analytical Engines")
    invite = await world.invite(
        organisation, EmailAddress("bob@example.com"), note="Join us!"
    )
    args = OpenInviteArgs(external_id=invite.external_id)

    result = await world.execute(OpenInviteUseCase, args, as_user=AS_GUEST)

    assert result == OpenInviteResult(
        status=InviteStatus.PENDING,
        email_address=EmailAddress("bob@example.com"),
        organisation_name=OrganisationName("Analytical Engines"),
        role=OrganisationRole.MEMBER,
        note=InviteNote("Join us!"),
        invited_by_name=UserName("Ada"),
        invited_by_email_address=DEFAULT_EMAIL_ADDRESS,
    )
    world.time.advance(days=INVITE_EXPIRES_IN_DAYS)
    late = await world.execute(OpenInviteUseCase, args, as_user=AS_GUEST)
    assert late.status == InviteStatus.EXPIRED


async def test_an_invite_outlives_who_made_it_but_not_the_organisation(
    world: World,
) -> None:
    """It still says who invited to what."""
    organisation = await world.create_organisation()
    invite = await world.invite(organisation, EmailAddress("carol@example.com"))
    args = OpenInviteArgs(external_id=invite.external_id)
    bob = await world.sign_up(EmailAddress("bob@example.com"))
    await world.add_member(organisation, bob, OrganisationRole.OWNER)

    await world.execute(CloseAccountUseCase, CloseAccountArgs())
    result = await world.execute(OpenInviteUseCase, args, as_user=AS_GUEST)
    assert result.status == InviteStatus.PENDING
    assert result.invited_by_name == UserName("Ada")

    # Nobody is left in it after that.
    await world.execute(CloseAccountUseCase, CloseAccountArgs(), as_user=bob)
    result = await world.execute(OpenInviteUseCase, args, as_user=AS_GUEST)
    assert result.status == InviteStatus.REVOKED


async def test_a_link_of_no_invite_opens_nothing(world: World) -> None:
    """Whoever guesses learns nothing."""
    with pytest.raises(InviteNotFoundError):
        await world.execute(
            OpenInviteUseCase,
            OpenInviteArgs(external_id=InviteExternalId.new_external_id()),
        )
