"""An offer to join an organisation."""

import abc
from typing import Final, assert_never

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.entity_name import EntityName
from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.context import DomainContext
from jupiter.framework.entity import (
    LeafSupportEntity,
    ParentLink,
    create_entity_action,
    entity,
    update_entity_action,
)
from jupiter.framework.errors import InputValidationError
from jupiter.framework.storage.repository import (
    EntityNotFoundError,
    LeafEntityRepository,
)
from octopon.core.common.email_address import EmailAddress
from octopon.core.users.sub.organisation.sub.invite.external_id import InviteExternalId
from octopon.core.users.sub.organisation.sub.invite.note import InviteNote
from octopon.core.users.sub.organisation.sub.invite.status import InviteStatus
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole

DEFAULT_INVITE_NAME: Final[EntityName] = EntityName("Invite")
INVITE_EXPIRES_IN_DAYS: Final[int] = 30


@entity("Organisation")
class Invite(LeafSupportEntity):
    """An offer to join an organisation, for one email address. One that is revoked is archived."""

    organisation: ParentLink
    # What its link has. Nobody can guess it, unlike the ref id.
    external_id: InviteExternalId
    email_address: EmailAddress
    # What whoever uses it gets.
    role: OrganisationRole
    note: InviteNote | None
    invited_by_user_ref_id: EntityId
    expires_time: Timestamp
    used_by_user_ref_id: EntityId | None

    @staticmethod
    @create_entity_action
    def new_invite(
        ctx: DomainContext,
        organisation_ref_id: EntityId,
        invited_by_user_ref_id: EntityId,
        email_address: EmailAddress,
        role: OrganisationRole,
        note: InviteNote | None,
    ) -> "Invite":
        """Create an invite, which is good for a while from now."""
        return Invite._create(
            ctx,
            name=DEFAULT_INVITE_NAME,
            organisation=ParentLink(organisation_ref_id),
            external_id=InviteExternalId.new_external_id(),
            email_address=email_address,
            role=role,
            note=note,
            invited_by_user_ref_id=invited_by_user_ref_id,
            expires_time=ctx.action_timestamp.add_minutes(
                INVITE_EXPIRES_IN_DAYS * 24 * 60
            ),
            used_by_user_ref_id=None,
        )

    @update_entity_action
    def mark_used(self, ctx: DomainContext, user_ref_id: EntityId) -> "Invite":
        """Use it up, as this user joined with it."""
        self.check_can_be_used(ctx.action_timestamp)
        return self._new_version(ctx, used_by_user_ref_id=user_ref_id)

    def check_can_be_used(self, right_now: Timestamp) -> None:
        """Fail if it cannot be used at this time, and say why."""
        status = self.status_at(right_now)
        match status:
            case InviteStatus.PENDING:
                return
            case InviteStatus.USED:
                raise InputValidationError("This invite was used already.")
            case InviteStatus.EXPIRED:
                raise InputValidationError("This invite has expired.")
            case InviteStatus.REVOKED:
                raise InputValidationError("This invite was revoked.")
            case _:
                assert_never(status)

    def status_at(self, right_now: Timestamp) -> InviteStatus:
        """What became of it by this time."""
        if self.used_by_user_ref_id is not None:
            return InviteStatus.USED
        if self.archived:
            return InviteStatus.REVOKED
        if right_now >= self.expires_time:
            return InviteStatus.EXPIRED
        return InviteStatus.PENDING


class InviteNotFoundError(EntityNotFoundError):
    """Error raised when an invite does not exist."""


class InviteRepository(LeafEntityRepository[Invite], abc.ABC):
    """A repository for invites."""

    @abc.abstractmethod
    async def load_by_external_id(self, external_id: InviteExternalId) -> Invite:
        """Load the invite that a link is for, whatever became of it."""
