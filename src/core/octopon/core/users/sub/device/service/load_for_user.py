"""Service for loading a device of a user."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.storage.repository import DomainUnitOfWork, EntityNotFoundError
from octopon.core.users.sub.device.root import Device


class LoadDeviceForUserService:
    """Loads a device of a user, and never one of somebody else."""

    async def do_it(
        self, uow: DomainUnitOfWork, user_ref_id: EntityId, ref_id: EntityId
    ) -> Device:
        """Load it. One of somebody else is missing, like one that never was."""
        device = await uow.get_for(Device).load_by_id(ref_id)
        if device.user.ref_id != user_ref_id:
            raise EntityNotFoundError(f"There is no device {ref_id}")
        return device
