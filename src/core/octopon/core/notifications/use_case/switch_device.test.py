"""Tests for switching the notifications of a device on or off."""

import pytest
from jupiter.framework.errors import InputValidationError
from jupiter.framework.storage.repository import EntityNotFoundError
from octopon.core.notifications.testing.builders import (
    an_address,
    settings_of,
    switch,
    turn_on,
)
from octopon.core.testing.world import World
from octopon.core.users.sub.device.testing.builders import register


async def test_a_device_goes_off_and_on_again(notifying_world: World) -> None:
    """At the address it had."""
    device = await turn_on(notifying_world)
    for is_on in (False, True):
        await switch(notifying_world, device, is_on=is_on)
        settings = await settings_of(notifying_world, device)
        assert settings is not None
        assert settings.is_on == is_on
        assert settings.push_address == an_address()


async def test_they_have_to_be_turned_on_from_the_device_first(
    notifying_world: World,
) -> None:
    """Only it knows its address."""
    device = await register(notifying_world)

    with pytest.raises(InputValidationError, match="from the device itself"):
        await switch(notifying_world, device, is_on=True)


async def test_nobody_switches_the_device_of_another(notifying_world: World) -> None:
    """It is not found."""
    grace = (await notifying_world.grace()).ref_id
    device = await turn_on(notifying_world)

    with pytest.raises(EntityNotFoundError):
        await switch(notifying_world, device, is_on=False, as_user=grace)
