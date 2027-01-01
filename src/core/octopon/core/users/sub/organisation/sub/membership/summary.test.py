"""Tests for what the members of an organisation see of each other."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from octopon.core.testing.config import make_domain_context
from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.root import Membership
from octopon.core.users.sub.organisation.sub.membership.summary import MemberSummary


async def test_a_member_is_a_user_with_a_role(world: World) -> None:
    """Since they joined."""
    ada = await world.user()
    membership = Membership.new_membership(
        make_domain_context(),
        organisation_ref_id=EntityId("12"),
        user_ref_id=ada.ref_id,
        role=OrganisationRole.OWNER,
    )

    assert MemberSummary.from_membership(membership, ada) == MemberSummary(
        ref_id=membership.ref_id,
        user_ref_id=ada.ref_id,
        name=ada.name,
        email_address=ada.email_address,
        role=OrganisationRole.OWNER,
        joined_time=DEFAULT_TEST_TIME,
    )
