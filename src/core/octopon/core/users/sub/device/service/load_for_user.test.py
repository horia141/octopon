"""Tests for loading a device of a user."""

import pytest
from jupiter.framework.storage.repository import EntityNotFoundError
from octopon.core.testing.world import World
from octopon.core.users.sub.device.service.load_for_user import (
    LoadDeviceForUserService,
)
from octopon.core.users.sub.device.testing.builders import register


async def test_it_is_only_there_for_who_has_it(world: World) -> None:
    """For somebody else it is missing."""
    device = await register(world)
    grace = await world.grace()

    async with world.uow() as uow:
        load = LoadDeviceForUserService()
        assert await load.do_it(uow, world.user_ref_id, device.ref_id) == device
        with pytest.raises(EntityNotFoundError):
            await load.do_it(uow, grace.ref_id, device.ref_id)
