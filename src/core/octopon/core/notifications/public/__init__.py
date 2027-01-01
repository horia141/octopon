"""What the other modules may use of notifications. The rest of it is its own.

Users have devices, and those have these settings. So nothing here may need users.
"""

from octopon.core.notifications.device_notification_settings import (
    DeviceNotificationSettings,
    DeviceNotificationSettingsRepository,
)

__all__ = ["DeviceNotificationSettings", "DeviceNotificationSettingsRepository"]
