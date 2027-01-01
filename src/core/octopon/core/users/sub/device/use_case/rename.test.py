"""Tests for renaming a device of the user."""

from octopon.core.testing.world import World
from octopon.core.users.sub.device.name import DeviceName
from octopon.core.users.sub.device.testing.builders import (
    a_browser_registering,
    devices_of,
    register,
)
from octopon.core.users.sub.device.use_case.rename import (
    RenameDeviceArgs,
    RenameDeviceUseCase,
)


async def test_it_keeps_the_name_when_it_is_used_again(world: World) -> None:
    """Also when it is something else by then."""
    device = await register(world)

    await world.execute(
        RenameDeviceUseCase,
        RenameDeviceArgs(device.ref_id, DeviceName("The old laptop")),
    )
    await register(world, a_browser_registering(default_name="Edge on Windows"))

    (renamed,) = await devices_of(world)
    assert renamed.name == DeviceName("The old laptop")
