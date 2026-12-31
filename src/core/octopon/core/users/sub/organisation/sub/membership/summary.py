"""What the members of an organisation see of each other."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.value import CompositeValue, value
from octopon.core.common.email_address import EmailAddress
from octopon.core.users.name import UserName
from octopon.core.users.root import User
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.root import Membership


@value
class MemberSummary(CompositeValue):
    """What the members of an organisation see of each other."""

    # That of the membership, and not of the user.
    ref_id: EntityId
    user_ref_id: EntityId
    name: UserName
    email_address: EmailAddress
    role: OrganisationRole
    joined_time: Timestamp

    @staticmethod
    def from_membership(membership: Membership, user: User) -> "MemberSummary":
        """What there is to see of this user in the organisation."""
        return MemberSummary(
            ref_id=membership.ref_id,
            user_ref_id=user.ref_id,
            name=user.name,
            email_address=user.email_address,
            role=membership.role,
            joined_time=membership.created_time,
        )
