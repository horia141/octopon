"""Tests for deleting the devices that a user has stopped using."""

from octopon.core.testing.world import World
from octopon.core.users.sub.device.service.remove_unseen import (
    RemoveUnseenDevicesService,
)
from octopon.core.users.sub.device.testing.builders import (
    ANOTHER_BROWSER,
    a_browser_registering,
    devices_of,
    register,
)


async def _remove(world: World) -> int:
    async with world.uow() as uow:
        return await RemoveUnseenDevicesService().do_it(
            world.domain_context(), uow, await world.user()
        )


async def test_one_goes_after_90_days_without_being_used(world: World) -> None:
    """Not a day earlier, and not one that was used since."""
    await register(world)
    world.time.advance(days=1)
    await register(world, a_browser_registering(ANOTHER_BROWSER))

    world.time.advance(days=89)
    assert await _remove(world) == 0

    world.time.advance(days=1)
    assert await _remove(world) == 1
    assert [it.device_id for it in await devices_of(world)] == [ANOTHER_BROWSER]


async def test_those_of_others_are_left_alone(world: World) -> None:
    """Each user has a day of their own, so it goes user by user."""
    grace = (await world.admin()).ref_id
    device = await register(world, as_user=grace)

    world.time.advance(days=91)

    assert await _remove(world) == 0
    assert await devices_of(world, as_user=grace) == [device]
