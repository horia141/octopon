"""Tests for registering the device that the user is on."""

import asyncio

from jupiter.framework.base.adate import ADate
from jupiter.framework.update_action import UpdateAction
from octopon.core.app import AppVersion
from octopon.core.common.timezone import Timezone
from octopon.core.testing.world import World
from octopon.core.users.sub.device.name import DeviceName
from octopon.core.users.sub.device.testing.builders import (
    A_BROWSER,
    a_browser_registering,
    devices_of,
    register,
)
from octopon.core.users.use_case.update import UpdateUserArgs, UpdateUserUseCase


async def test_a_new_one_is_named_for_what_it_is(world: World) -> None:
    """And was seen today."""
    device = await register(world)

    assert await devices_of(world) == [device]
    assert device.device_id == A_BROWSER
    assert device.name == DeviceName("Chrome on Windows")
    assert device.last_seen_on == ADate.from_timestamp(world.time.get_current_time())


async def test_one_seen_before_is_not_there_twice(world: World) -> None:
    """It says what it is by now."""
    before = await register(world)
    world.time.advance(days=3)

    after = await register(world, a_browser_registering(app_version="0.2.0"))

    assert await devices_of(world) == [after]
    assert after.ref_id == before.ref_id
    assert after.app_version == AppVersion("0.2.0")
    assert after.last_seen_on == before.last_seen_on.add_days(3)


async def test_the_day_is_that_of_the_user(world: World) -> None:
    """Somewhere far to the east it is tomorrow already, or not yet in the west."""
    days = set()
    for timezone in ("Pacific/Kiritimati", "Pacific/Pago_Pago"):
        await world.execute(
            UpdateUserUseCase,
            UpdateUserArgs(
                name=UpdateAction.do_nothing(),
                timezone=UpdateAction.change_to(Timezone(timezone)),
            ),
        )
        days.add((await register(world)).last_seen_on)

    # They are 25 hours apart.
    assert len(days) == 2


async def test_tabs_that_open_together_are_one_device(world: World) -> None:
    """Each of them says that it is there."""
    await asyncio.gather(*(register(world) for _ in range(5)))

    assert len(await devices_of(world)) == 1
