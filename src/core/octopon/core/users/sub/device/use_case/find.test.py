"""Tests for finding the devices of the user."""

from octopon.core.testing.world import World
from octopon.core.users.sub.device.testing.builders import (
    A_BROWSER,
    ANOTHER_BROWSER,
    a_browser_registering,
    devices_of,
    register,
)


async def test_the_last_seen_is_first(world: World) -> None:
    """One used today comes before one that was added later and used yesterday."""
    await register(world)
    await register(world, a_browser_registering(ANOTHER_BROWSER))

    world.time.advance(days=1)
    await register(world)

    assert [it.device_id for it in await devices_of(world)] == [
        A_BROWSER,
        ANOTHER_BROWSER,
    ]


async def test_only_their_own_are_there(world: World) -> None:
    """The same browser is a device for each user who signs in from it."""
    grace = (await world.admin()).ref_id
    of_ada = await register(world)
    of_grace = await register(world, as_user=grace)

    assert of_ada.ref_id != of_grace.ref_id
    assert await devices_of(world) == [of_ada]
    assert await devices_of(world, as_user=grace) == [of_grace]
