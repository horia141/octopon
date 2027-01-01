"""Tests for an invite."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from octopon.core.archival_reason import OctoponArchivalReason
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.config import make_domain_context
from octopon.core.users.sub.organisation.sub.invite.root import (
    INVITE_EXPIRES_IN_DAYS,
    Invite,
)
from octopon.core.users.sub.organisation.sub.invite.status import InviteStatus
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole

_CTX = make_domain_context()
_EXPIRES = DEFAULT_TEST_TIME.add_minutes(INVITE_EXPIRES_IN_DAYS * 24 * 60)


def _invite() -> Invite:
    return Invite.new_invite(
        _CTX,
        organisation_ref_id=EntityId("12"),
        invited_by_user_ref_id=EntityId("1"),
        email_address=EmailAddress("bob@example.com"),
        role=OrganisationRole.MEMBER,
        note=None,
    )


def test_an_invite_can_be_used_for_thirty_days() -> None:
    """And not at the end of the last one."""
    invite = _invite()

    assert invite.expires_time == _EXPIRES
    assert invite.status_at(DEFAULT_TEST_TIME) == InviteStatus.PENDING
    assert invite.status_at(_EXPIRES.subtract_minutes(1)) == InviteStatus.PENDING
    assert invite.status_at(_EXPIRES) == InviteStatus.EXPIRED
    invite.check_can_be_used(DEFAULT_TEST_TIME)


def test_an_invite_is_used_once() -> None:
    """It says who by."""
    used = _invite().mark_used(_CTX, EntityId("2"))

    assert used.used_by_user_ref_id == EntityId("2")
    # It does not expire anymore either.
    assert used.status_at(_EXPIRES) == InviteStatus.USED
    with pytest.raises(InputValidationError, match="used already"):
        used.mark_used(_CTX, EntityId("3"))


def test_an_invite_that_cannot_be_used_says_why() -> None:
    """Whoever got it can ask for a new one then."""
    revoked = _invite().mark_archived(_CTX, OctoponArchivalReason.USER)

    assert revoked.status_at(DEFAULT_TEST_TIME) == InviteStatus.REVOKED
    with pytest.raises(InputValidationError, match="revoked"):
        revoked.check_can_be_used(DEFAULT_TEST_TIME)
    with pytest.raises(InputValidationError, match="expired"):
        _invite().check_can_be_used(_EXPIRES)
