"""Tests for loading the device that a user is on."""

from octopon.core.testing.world import World
from octopon.core.users.sub.device.service.load_current import (
    LoadCurrentDeviceService,
)
from octopon.core.users.sub.device.testing.builders import (
    A_BROWSER,
    ANOTHER_BROWSER,
    register,
)


async def test_a_device_is_found_among_those_of_the_user(world: World) -> None:
    """The same browser is another device for another user."""
    grace = (await world.admin()).ref_id
    device = await register(world)
    await register(world, as_user=grace)

    async with world.uow() as uow:
        service = LoadCurrentDeviceService()
        assert await service.do_it(uow, world.user_ref_id, A_BROWSER) == device
        assert await service.do_it(uow, world.user_ref_id, ANOTHER_BROWSER) is None
