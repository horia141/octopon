"""Tests for loading the notifications of the user."""

from octopon.core.notifications.device_notifications import DeviceNotifications
from octopon.core.notifications.push_channel import PushChannel
from octopon.core.notifications.testing.builders import turn_on
from octopon.core.notifications.use_case.load import (
    LoadNotificationsArgs,
    LoadNotificationsUseCase,
)
from octopon.core.testing.recording_notification_sender import (
    A_WEB_PUSH_PUBLIC_KEY,
)
from octopon.core.testing.world import World
from octopon.core.users.sub.device.testing.builders import (
    ANOTHER_BROWSER,
    a_browser_registering,
    register,
)


async def test_the_devices_of_the_user_come_back(notifying_world: World) -> None:
    """Those that they were ever turned on for, and nobody else's."""
    grace = (await notifying_world.grace()).ref_id
    await turn_on(notifying_world, "two", as_user=grace)
    device = await turn_on(notifying_world)
    await register(notifying_world, a_browser_registering(ANOTHER_BROWSER))

    result = await notifying_world.execute(
        LoadNotificationsUseCase, LoadNotificationsArgs()
    )

    assert result.devices == [
        DeviceNotifications(device.ref_id, is_on=True, is_connected=True)
    ]
    assert result.channels == list(PushChannel)
    assert result.web_push_public_key == A_WEB_PUSH_PUBLIC_KEY
