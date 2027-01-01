"""Tests for turning notifications on for a device."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.notifications.testing.builders import (
    an_address,
    settings_of,
    switch,
    turn_on,
)
from octopon.core.notifications.use_case.turn_on import (
    TurnOnNotificationsArgs,
    TurnOnNotificationsUseCase,
)
from octopon.core.testing.world import World
from octopon.core.users.sub.device.testing.builders import A_BROWSER


async def test_the_device_is_on(notifying_world: World) -> None:
    """At the address it came with."""
    device = await turn_on(notifying_world)

    settings = await settings_of(notifying_world, device)
    assert settings is not None
    assert settings.user_ref_id == notifying_world.user_ref_id
    assert settings.is_on
    assert settings.push_address == an_address()


async def test_a_device_that_was_switched_off_is_on_again(
    notifying_world: World,
) -> None:
    """At the new address."""
    device = await turn_on(notifying_world)
    await switch(notifying_world, device, is_on=False)

    await turn_on(notifying_world, "two")

    settings = await settings_of(notifying_world, device)
    assert settings is not None
    assert settings.is_on
    assert settings.push_address == an_address("two")


async def test_the_browser_goes_to_whoever_turns_them_on_last(
    notifying_world: World,
) -> None:
    """So nobody gets there what is meant for somebody else."""
    grace = (await notifying_world.admin()).ref_id
    before = await turn_on(notifying_world)

    after = await turn_on(notifying_world, as_user=grace)

    settings, graces = await settings_of(notifying_world, before), await settings_of(
        notifying_world, after
    )
    assert settings is not None
    assert settings.push_address is None
    assert graces is not None
    assert graces.push_address == an_address()


async def test_a_device_not_in_the_list_is_refused(notifying_world: World) -> None:
    """It has to be registered first, which opening ThoughtForge does."""
    with pytest.raises(InputValidationError):
        await notifying_world.execute(
            TurnOnNotificationsUseCase,
            TurnOnNotificationsArgs(device_id=A_BROWSER, push_address=an_address()),
        )


async def test_the_history_has_no_address(notifying_world: World) -> None:
    """Whoever has one can tell where somebody is reached."""
    await turn_on(notifying_world)

    (
        records,
        _,
    ) = await notifying_world.invocation_recorder.find_all_invocation_records_by_context_str(
        f"user:{notifying_world.user_ref_id}", 0, 10
    )
    [record] = [it for it in records if it.name == TurnOnNotificationsUseCase.__name__]
    assert "fcm" not in str(record)
    assert "web-push" not in str(record)
