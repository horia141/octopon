"""Service for deleting the devices that a user has stopped using."""

from typing import Final

from jupiter.framework.context import DomainContext
from jupiter.framework.storage.repository import DomainUnitOfWork
from octopon.core.users.root import User
from octopon.core.users.sub.device.root import Device
from octopon.core.users.sub.device.service.remove import RemoveDeviceService

# Whoever signs in stays so for a month at most, so nobody is signed in on a device
# that was not seen for this long.
_UNSEEN_DAYS_TO_KEEP: Final[int] = 90


class RemoveUnseenDevicesService:
    """Deletes the devices that a user was not seen on for 90 days."""

    async def do_it(self, ctx: DomainContext, uow: DomainUnitOfWork, user: User) -> int:
        """Delete them, and say how many there were."""
        oldest_to_keep = user.local_date(ctx.action_timestamp).subtract_days(
            _UNSEEN_DAYS_TO_KEEP
        )
        unseen = [
            device
            for device in await uow.get_for(Device).find_all(parent_ref_id=user.ref_id)
            if device.last_seen_on < oldest_to_keep
        ]
        for device in unseen:
            await RemoveDeviceService().do_it(ctx, uow, device)
        return len(unseen)
