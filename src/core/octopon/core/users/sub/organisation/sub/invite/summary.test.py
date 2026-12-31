"""Tests for what an owner sees of an invite."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.config import make_domain_context
from octopon.core.users.sub.organisation.sub.invite.note import InviteNote
from octopon.core.users.sub.organisation.sub.invite.root import Invite
from octopon.core.users.sub.organisation.sub.invite.status import InviteStatus
from octopon.core.users.sub.organisation.sub.invite.summary import InviteSummary
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole


def test_an_owner_sees_what_became_of_an_invite() -> None:
    """By the time that they look."""
    invite = Invite.new_invite(
        make_domain_context(),
        organisation_ref_id=EntityId("12"),
        invited_by_user_ref_id=EntityId("1"),
        email_address=EmailAddress("bob@example.com"),
        role=OrganisationRole.OWNER,
        note=InviteNote("Join us!"),
    )

    assert InviteSummary.from_invite(invite, DEFAULT_TEST_TIME) == InviteSummary(
        ref_id=invite.ref_id,
        external_id=invite.external_id,
        email_address=EmailAddress("bob@example.com"),
        role=OrganisationRole.OWNER,
        note=InviteNote("Join us!"),
        status=InviteStatus.PENDING,
        created_time=DEFAULT_TEST_TIME,
        expires_time=invite.expires_time,
    )
    assert (
        InviteSummary.from_invite(invite, invite.expires_time).status
        == InviteStatus.EXPIRED
    )
