"""Tests for taking a push address over."""

from octopon.core.notifications.service.take_over_address import (
    TakeOverAddressService,
)
from octopon.core.notifications.testing.builders import (
    an_address,
    settings_of,
    turn_on,
)
from octopon.core.testing.world import World
from octopon.core.users.sub.device.testing.builders import ANOTHER_BROWSER


async def test_everyone_else_loses_the_address(notifying_world: World) -> None:
    """Whoever's they are, and not those with another one."""
    grace = (await notifying_world.admin()).ref_id
    ours = await turn_on(notifying_world, "one")
    other = await turn_on(notifying_world, "two", ANOTHER_BROWSER)
    graces = await turn_on(notifying_world, "three", as_user=grace)

    async with notifying_world.uow() as uow:
        await TakeOverAddressService().do_it(
            notifying_world.domain_context(), uow, graces.ref_id, an_address("one")
        )
        await TakeOverAddressService().do_it(
            notifying_world.domain_context(), uow, graces.ref_id, an_address("three")
        )

    addresses = {}
    for device in (ours, other, graces):
        settings = await settings_of(notifying_world, device)
        assert settings is not None
        addresses[device.ref_id] = settings.push_address
    assert addresses == {
        ours.ref_id: None,
        other.ref_id: an_address("two"),
        graces.ref_id: an_address("three"),
    }
