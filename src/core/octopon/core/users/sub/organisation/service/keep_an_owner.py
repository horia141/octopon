"""Service for making sure that an organisation always has an owner."""

from jupiter.framework.errors import InputValidationError
from jupiter.framework.storage.repository import DomainUnitOfWork
from octopon.core.users.sub.organisation.root import OrganisationRepository
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.root import Membership


class KeepAnOwnerService:
    """Makes sure that an organisation has an owner without this member.

    It goes before anything that takes a member away, or the role of an owner.
    Until the unit of work is done, no other can do the same. So of two owners
    who leave at the same moment, only one can.
    """

    async def do_it(self, uow: DomainUnitOfWork, membership: Membership) -> None:
        """Fail if this member is the only owner."""
        await uow.get(OrganisationRepository).lock(membership.parent_ref_id)
        if await self.is_only_owner(uow, membership):
            raise InputValidationError(
                "An organisation needs an owner, and there is no other one."
            )

    async def is_only_owner(
        self, uow: DomainUnitOfWork, membership: Membership
    ) -> bool:
        """Whether nobody else is an owner. That can change right after."""
        memberships = await uow.get_for(Membership).find_all_generic(
            parent_ref_id=membership.parent_ref_id
        )
        owners = [it.ref_id for it in memberships if it.role == OrganisationRole.OWNER]
        return owners == [membership.ref_id]
