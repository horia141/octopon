"""Those who work on the same apps."""

import abc

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.entity import (
    ContainsMany,
    IsRefId,
    RootEntity,
    create_entity_action,
    entity,
)
from jupiter.framework.storage.repository import (
    EntityNotFoundError,
    RootEntityRepository,
)
from octopon.core.users.sub.organisation.name import OrganisationName
from octopon.core.users.sub.organisation.sub.invite.root import Invite
from octopon.core.users.sub.organisation.sub.membership.root import Membership


@entity
class Organisation(RootEntity):
    """Those who work on the same apps: a company, a team or one person."""

    name: OrganisationName

    # At least one of them is of an owner.
    memberships = ContainsMany(Membership, organisation_ref_id=IsRefId())
    invites = ContainsMany(Invite, organisation_ref_id=IsRefId())

    @staticmethod
    @create_entity_action
    def new_organisation(ctx: DomainContext, name: OrganisationName) -> "Organisation":
        """Create a new organisation."""
        return Organisation._create(ctx, name=name)


class OrganisationNotFoundError(EntityNotFoundError):
    """Error raised when an organisation does not exist, as far as whoever asks may know."""


class OrganisationRepository(RootEntityRepository[Organisation], abc.ABC):
    """A repository for organisations."""

    @abc.abstractmethod
    async def lock(self, ref_id: EntityId) -> None:
        """Have others wait who want to lock it too, until this unit of work is done.

        Whatever has to be true of all the members or invites together is only so
        if one change to them at a time is made. So a use case locks the
        organisation first, and then looks at what there is.
        """
