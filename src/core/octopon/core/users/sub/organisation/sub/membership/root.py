"""That a user is in an organisation."""

from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.entity_name import EntityName
from jupiter.framework.context import DomainContext
from jupiter.framework.entity import (
    LeafSupportEntity,
    ParentLink,
    create_entity_action,
    entity,
    update_entity_action,
)
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole

DEFAULT_MEMBERSHIP_NAME: Final[EntityName] = EntityName("Membership")


@entity("Organisation")
class Membership(LeafSupportEntity):
    """That a user is in an organisation, and what they may do there."""

    organisation: ParentLink
    user_ref_id: EntityId
    role: OrganisationRole

    @staticmethod
    @create_entity_action
    def new_membership(
        ctx: DomainContext,
        organisation_ref_id: EntityId,
        user_ref_id: EntityId,
        role: OrganisationRole,
    ) -> "Membership":
        """Create a new membership."""
        return Membership._create(
            ctx,
            name=DEFAULT_MEMBERSHIP_NAME,
            organisation=ParentLink(organisation_ref_id),
            user_ref_id=user_ref_id,
            role=role,
        )

    @update_entity_action
    def change_role(self, ctx: DomainContext, role: OrganisationRole) -> "Membership":
        """Change what they may do there."""
        return self._new_version(ctx, role=role)
