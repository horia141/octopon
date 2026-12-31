"""Tests for a membership."""

from jupiter.framework.base.entity_id import EntityId
from octopon.core.testing.config import make_domain_context
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.root import Membership


def test_a_membership_connects_a_user_and_an_organisation() -> None:
    """With the role that they have there."""
    membership = Membership.new_membership(
        make_domain_context(),
        organisation_ref_id=EntityId("12"),
        user_ref_id=EntityId("1"),
        role=OrganisationRole.OWNER,
    )

    assert membership.parent_ref_id == EntityId("12")
    assert membership.user_ref_id == EntityId("1")
    assert membership.role == OrganisationRole.OWNER
