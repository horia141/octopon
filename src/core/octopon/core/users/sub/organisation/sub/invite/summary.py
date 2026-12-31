"""What an owner sees of an invite."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.value import CompositeValue, value
from octopon.core.common.email_address import EmailAddress
from octopon.core.users.sub.organisation.sub.invite.external_id import InviteExternalId
from octopon.core.users.sub.organisation.sub.invite.note import InviteNote
from octopon.core.users.sub.organisation.sub.invite.root import Invite
from octopon.core.users.sub.organisation.sub.invite.status import InviteStatus
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole


@value
class InviteSummary(CompositeValue):
    """What an owner sees of an invite, with what became of it."""

    ref_id: EntityId
    external_id: InviteExternalId
    email_address: EmailAddress
    role: OrganisationRole
    note: InviteNote | None
    status: InviteStatus
    created_time: Timestamp
    expires_time: Timestamp

    @staticmethod
    def from_invite(invite: Invite, right_now: Timestamp) -> "InviteSummary":
        """What there is to see of this one at this time."""
        return InviteSummary(
            ref_id=invite.ref_id,
            external_id=invite.external_id,
            email_address=invite.email_address,
            role=invite.role,
            note=invite.note,
            status=invite.status_at(right_now),
            created_time=invite.created_time,
            expires_time=invite.expires_time,
        )
