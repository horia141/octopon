"""Tests for what a user sees of the notifications of a device."""

from jupiter.framework.base.entity_id import EntityId
from octopon.core.notifications.device_notification_settings import (
    DeviceNotificationSettings,
)
from octopon.core.notifications.device_notifications import DeviceNotifications
from octopon.core.notifications.testing.builders import an_address
from octopon.core.testing.config import make_domain_context


def test_the_address_itself_is_not_shown() -> None:
    """Only whether there is one."""
    ctx = make_domain_context()
    settings = DeviceNotificationSettings.new_device_notification_settings(
        ctx, EntityId("7"), EntityId("1"), an_address()
    )

    assert DeviceNotifications.from_settings(settings) == DeviceNotifications(
        EntityId("7"), is_on=True, is_connected=True
    )
    away = settings.switch(ctx, is_on=False).disconnect(ctx)
    assert DeviceNotifications.from_settings(away) == DeviceNotifications(
        EntityId("7"), is_on=False, is_connected=False
    )
