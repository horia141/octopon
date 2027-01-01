"""Tests for sending a notification to a device."""

from octopon.core.notifications.push_answer import PushAnswer
from octopon.core.notifications.service.send_to_device import SendToDeviceService
from octopon.core.notifications.testing.builders import (
    a_notification,
    an_address,
    settings_of,
    turn_on,
)
from octopon.core.testing.world import World
from octopon.core.users.sub.device.root import Device


async def _send(
    notifying_world: World, device: Device, address: str = "one"
) -> PushAnswer:
    return await SendToDeviceService(
        notifying_world.ports.domain_storage_engine, notifying_world.notification_sender
    ).do_it(
        notifying_world.domain_context(),
        device.ref_id,
        an_address(address),
        a_notification(),
    )


async def test_it_goes_to_the_address(notifying_world: World) -> None:
    """And the device keeps it."""
    device = await turn_on(notifying_world)

    assert await _send(notifying_world, device) == PushAnswer.SENT

    assert notifying_world.notification_sender.sent == [
        (an_address(), a_notification())
    ]
    settings = await settings_of(notifying_world, device)
    assert settings is not None
    assert settings.push_address == an_address()


async def test_the_address_of_a_device_that_is_gone_is_forgotten(
    notifying_world: World,
) -> None:
    """It stays on, for when it is back."""
    device = await turn_on(notifying_world)
    notifying_world.notification_sender.answers = [PushAnswer.DEVICE_GONE]

    assert await _send(notifying_world, device) == PushAnswer.DEVICE_GONE

    after = await settings_of(notifying_world, device)
    assert after is not None
    assert after.push_address is None
    assert after.is_on


async def test_an_address_the_device_got_since_is_kept(notifying_world: World) -> None:
    """It was the old one that nothing answers at."""
    device = await turn_on(notifying_world, "two")
    notifying_world.notification_sender.answers = [PushAnswer.DEVICE_GONE]

    await _send(notifying_world, device, "one")

    settings = await settings_of(notifying_world, device)
    assert settings is not None
    assert settings.push_address == an_address("two")
