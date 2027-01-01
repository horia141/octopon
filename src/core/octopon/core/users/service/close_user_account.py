"""Service for closing the account of a user."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.errors import InputValidationError
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.utils.generic_full_archiver import generic_full_archiver
from octopon.core.archival_reason import OctoponArchivalReason
from octopon.core.users.role import UserRole
from octopon.core.users.root import User, UserRepository
from octopon.core.users.sub.device.root import Device
from octopon.core.users.sub.device.service.remove import RemoveDeviceService
from octopon.core.users.sub.organisation.root import (
    Organisation,
    OrganisationRepository,
)
from octopon.core.users.sub.organisation.service.keep_an_owner import KeepAnOwnerService
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.root import Membership


class CloseUserAccountService:
    """Closes the account of a user.

    The user and what is theirs is archived, and not deleted, so that nobody can
    sign up with their address again. An organisation where nobody else is goes
    the same way. Their devices are deleted. They leave the others, which have to have another owner. If it is an
    admin who removes them, the member who joined first becomes that.

    The account of an admin cannot be closed.
    """

    async def do_it(
        self,
        ctx: DomainContext,
        uow: DomainUnitOfWork,
        user_ref_id: EntityId,
        reason: OctoponArchivalReason,
    ) -> None:
        """Close it, or fail if it cannot be."""
        user = await uow.get(UserRepository).load_to_change(user_ref_id)
        if user.role == UserRole.ADMIN:
            raise InputValidationError(
                "An admin cannot be removed, or close their account."
            )

        # Somebody could be joining one of them right now, or leaving. All are
        # locked in the same order, so that two who close do not wait for each other.
        memberships = await uow.get_for(Membership).find_all_generic(
            user_ref_id=[user.ref_id]
        )
        for ref_id in sorted(
            (it.parent_ref_id for it in memberships), key=lambda it: it.as_int()
        ):
            await uow.get(OrganisationRepository).lock(ref_id)

        that_go, without_owner = await self.look_ahead(uow, user)
        if reason == OctoponArchivalReason.ADMIN:
            for organisation in without_owner:
                await self._make_another_owner(ctx, uow, organisation, user)
        elif without_owner:
            names = ", ".join(str(it.name) for it in without_owner)
            raise InputValidationError(
                f"There are others in {names}, and no other owner. "
                "Make one of them an owner first."
            )

        for organisation in that_go:
            await generic_full_archiver(
                ctx, uow, Organisation, organisation.ref_id, reason
            )
        for membership in await uow.get_for(Membership).find_all_generic(
            user_ref_id=[user.ref_id]
        ):
            await uow.get_for(Membership).remove(ctx, membership.ref_id)
        for device in await uow.get_for(Device).find_all(parent_ref_id=user.ref_id):
            await RemoveDeviceService().do_it(ctx, uow, device)
        await generic_full_archiver(ctx, uow, User, user.ref_id, reason)

    async def look_ahead(
        self, uow: DomainUnitOfWork, user: User
    ) -> tuple[list[Organisation], list[Organisation]]:
        """What closing it does to organisations. That can change right after.

        First those that go with it, as nobody else is there. Then those that
        would have no owner, so that it cannot be closed.
        """
        that_go: list[Organisation] = []
        without_owner: list[Organisation] = []
        for membership in await uow.get_for(Membership).find_all_generic(
            user_ref_id=[user.ref_id]
        ):
            if not await KeepAnOwnerService().is_only_owner(uow, membership):
                continue
            organisation = await uow.get_for(Organisation).load_by_id(
                membership.parent_ref_id
            )
            everybody = await uow.get_for(Membership).find_all_generic(
                parent_ref_id=organisation.ref_id
            )
            (that_go if len(everybody) == 1 else without_owner).append(organisation)
        return that_go, without_owner

    async def _make_another_owner(
        self,
        ctx: DomainContext,
        uow: DomainUnitOfWork,
        organisation: Organisation,
        instead_of: User,
    ) -> None:
        """Make the member who joined first the owner, instead of the only one there is."""
        others = [
            it
            for it in await uow.get_for(Membership).find_all_generic(
                parent_ref_id=organisation.ref_id
            )
            if it.user_ref_id != instead_of.ref_id
        ]
        first = min(others, key=lambda it: (it.created_time, it.ref_id.as_int()))
        await uow.get_for(Membership).save(
            first.change_role(ctx, OrganisationRole.OWNER)
        )
