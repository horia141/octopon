"""Tests for deleting a device of a user."""

from octopon.core.notifications.testing.builders import settings_of, turn_on
from octopon.core.testing.world import World
from octopon.core.users.sub.device.device_id import DeviceId
from octopon.core.users.sub.device.service.remove import RemoveDeviceService
from octopon.core.users.sub.device.testing.builders import (
    ANOTHER_BROWSER,
    a_browser_registering,
    devices_of,
    register,
)


async def test_a_device_goes_with_its_notifications(notifying_world: World) -> None:
    """If it had any, and the others stay."""
    with_some = await turn_on(notifying_world)
    without = await register(notifying_world, a_browser_registering(ANOTHER_BROWSER))
    stays = await turn_on(notifying_world, "three", DeviceId("3" * 64))

    async with notifying_world.uow() as uow:
        for device in (with_some, without):
            await RemoveDeviceService().do_it(
                notifying_world.domain_context(), uow, device
            )

    assert await devices_of(notifying_world) == [stays]
    assert await settings_of(notifying_world, with_some) is None
    assert await settings_of(notifying_world, stays) is not None
