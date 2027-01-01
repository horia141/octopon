"""Tests for no longer sending anything to a device."""

from octopon.core.notifications.testing.builders import settings_of, turn_on
from octopon.core.notifications.use_case.disconnect import (
    DisconnectNotificationsArgs,
    DisconnectNotificationsUseCase,
)
from octopon.core.testing.world import World
from octopon.core.users.sub.device.testing.builders import A_BROWSER, register


async def _disconnect(notifying_world: World) -> None:
    await notifying_world.execute(
        DisconnectNotificationsUseCase, DisconnectNotificationsArgs(A_BROWSER)
    )


async def test_the_address_goes_and_it_stays_on(notifying_world: World) -> None:
    """For when the user is back."""
    device = await turn_on(notifying_world)

    await _disconnect(notifying_world)

    settings = await settings_of(notifying_world, device)
    assert settings is not None
    assert settings.push_address is None
    assert settings.is_on


async def test_a_device_without_any_is_left_as_it_is(notifying_world: World) -> None:
    """Whoever signs out does it, and most have none."""
    await _disconnect(notifying_world)
    device = await register(notifying_world)
    await _disconnect(notifying_world)

    assert await settings_of(notifying_world, device) is None
