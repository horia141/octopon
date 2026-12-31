"""What an admin sees about a user."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.value import CompositeValue, value
from octopon.core.common.email_address import EmailAddress
from octopon.core.users.name import UserName
from octopon.core.users.role import UserRole
from octopon.core.users.root import User


@value
class AdminUserSummary(CompositeValue):
    """What an admin sees about a user.

    Made for the admin, so that a field added to the user is never shown to an admin
    by accident. Of their organisations it only says how many there are.
    """

    ref_id: EntityId
    name: UserName
    email_address: EmailAddress
    role: UserRole
    verified: bool
    organisation_count: int

    @staticmethod
    def from_user(user: User, organisation_count: int) -> "AdminUserSummary":
        """Build the summary of a user."""
        return AdminUserSummary(
            ref_id=user.ref_id,
            name=user.name,
            email_address=user.email_address,
            role=user.role,
            verified=user.verified,
            organisation_count=organisation_count,
        )
