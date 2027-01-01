"""Tests for loading a device of the user."""

from octopon.core.testing.world import World
from octopon.core.users.sub.device.testing.builders import register
from octopon.core.users.sub.device.use_case.load import (
    LoadDeviceArgs,
    LoadDeviceUseCase,
)


async def test_it_says_what_the_device_is(world: World) -> None:
    """As it was registered."""
    device = await register(world)

    result = await world.execute(LoadDeviceUseCase, LoadDeviceArgs(device.ref_id))

    assert result.device == device
