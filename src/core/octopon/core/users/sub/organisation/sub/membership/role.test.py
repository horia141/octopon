"""Tests for what a member may do."""

import pytest
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole

_MEMBER = OrganisationRole.MEMBER
_OWNER = OrganisationRole.OWNER


@pytest.mark.parametrize(
    ("has", "needed", "enough"),
    [
        (_MEMBER, _MEMBER, True),
        (_MEMBER, _OWNER, False),
        (_OWNER, _MEMBER, True),
        (_OWNER, _OWNER, True),
    ],
)
def test_an_owner_may_do_what_a_member_may(
    has: OrganisationRole, needed: OrganisationRole, enough: bool
) -> None:
    """And not the other way around."""
    assert has.is_enough_for(needed) == enough
