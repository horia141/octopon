"""Service for loading the device that a user is on."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.storage.repository import DomainUnitOfWork
from octopon.core.users.sub.device.device_id import DeviceId
from octopon.core.users.sub.device.root import Device


class LoadCurrentDeviceService:
    """Loads the device that a user is on, by the id that the browser has."""

    async def do_it(
        self, uow: DomainUnitOfWork, user_ref_id: EntityId, device_id: DeviceId
    ) -> Device | None:
        """The device, or None when it is not among those of the user."""
        devices = await uow.get_for(Device).find_all_generic(
            parent_ref_id=user_ref_id, allow_archived=False, device_id=device_id
        )
        return devices[0] if devices else None
