"""Whether a device gets notifications, as its user sees it."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.value import CompositeValue, value
from octopon.core.notifications.device_notification_settings import (
    DeviceNotificationSettings,
)


@value
class DeviceNotifications(CompositeValue):
    """Whether a device gets notifications, as its user sees it: without where they are sent."""

    device_ref_id: EntityId
    is_on: bool
    # Whether there is somewhere to send them to. There is not once the user signed
    # out there, or the browser stopped taking them.
    is_connected: bool

    @staticmethod
    def from_settings(settings: DeviceNotificationSettings) -> "DeviceNotifications":
        """What there is to see of what is kept."""
        return DeviceNotifications(
            device_ref_id=settings.key,
            is_on=settings.is_on,
            is_connected=settings.push_address is not None,
        )
