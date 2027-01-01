"""Service for deleting a device of a user."""

from jupiter.framework.context import DomainContext
from jupiter.framework.storage.repository import DomainUnitOfWork
from octopon.core.notifications.public import (
    DeviceNotificationSettingsRepository,
)
from octopon.core.users.sub.device.root import Device


class RemoveDeviceService:
    """Deletes a device of a user, and whether it gets notifications with it."""

    async def do_it(
        self, ctx: DomainContext, uow: DomainUnitOfWork, device: Device
    ) -> None:
        """Delete it."""
        settings_repository = uow.get(DeviceNotificationSettingsRepository)
        if await settings_repository.load_by_key_optional(device.ref_id) is not None:
            await settings_repository.remove(device.ref_id)
        await uow.get_for(Device).remove(ctx, device.ref_id)
