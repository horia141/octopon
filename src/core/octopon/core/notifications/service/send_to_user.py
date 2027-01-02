"""Send a notification to a user."""

import asyncio
from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.storage.repository import DomainStorageEngine
from octopon.core.notifications.device_notification_settings import (
    DeviceNotificationSettingsRepository,
)
from octopon.core.notifications.notification import Notification
from octopon.core.notifications.notification_sender import NotificationSender
from octopon.core.notifications.service.send_to_device import SendToDeviceService


class SendToUserService:
    """Send a notification to all devices of a user that they turned them on for."""

    _storage_engine: Final[DomainStorageEngine]
    _sender: Final[NotificationSender]

    def __init__(
        self, storage_engine: DomainStorageEngine, sender: NotificationSender
    ) -> None:
        """Constructor."""
        self._storage_engine = storage_engine
        self._sender = sender

    async def do_it(
        self, ctx: DomainContext, user_ref_id: EntityId, notification: Notification
    ) -> None:
        """Send it, outside of any transaction. Nobody hears if it did not work."""
        async with self._storage_engine.get_unit_of_work() as uow:
            devices = await uow.get(
                DeviceNotificationSettingsRepository
            ).find_all_for_user(user_ref_id)
        send_to_device = SendToDeviceService(self._storage_engine, self._sender)
        await asyncio.gather(
            *(
                send_to_device.do_it(ctx, it.key, it.push_address, notification)
                for it in devices
                if it.is_on and it.push_address is not None
            )
        )
