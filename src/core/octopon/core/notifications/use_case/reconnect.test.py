"""Tests for noting where a device gets its pushes now."""

from jupiter.framework.base.entity_id import EntityId
from octopon.core.notifications.testing.builders import (
    an_address,
    settings_of,
    turn_on,
)
from octopon.core.notifications.use_case.disconnect import (
    DisconnectNotificationsArgs,
    DisconnectNotificationsUseCase,
)
from octopon.core.notifications.use_case.reconnect import (
    ReconnectNotificationsArgs,
    ReconnectNotificationsUseCase,
)
from octopon.core.testing.world import World
from octopon.core.users.sub.device.testing.builders import A_BROWSER, register


async def _reconnect(
    notifying_world: World, address: str = "one", as_user: EntityId | None = None
) -> None:
    await notifying_world.execute(
        ReconnectNotificationsUseCase,
        ReconnectNotificationsArgs(
            device_id=A_BROWSER, push_address=an_address(address)
        ),
        as_user=as_user,
    )


async def test_who_logs_in_again_gets_their_nudges_back(notifying_world: World) -> None:
    """Even when somebody else had the browser in the meantime."""
    grace = (await notifying_world.admin()).ref_id
    device = await turn_on(notifying_world)
    await notifying_world.execute(
        DisconnectNotificationsUseCase, DisconnectNotificationsArgs(A_BROWSER)
    )
    graces = await turn_on(notifying_world, as_user=grace)

    await _reconnect(notifying_world)

    settings, hers = await settings_of(notifying_world, device), await settings_of(
        notifying_world, graces
    )
    assert settings is not None
    assert settings.push_address == an_address()
    assert hers is not None
    assert hers.push_address is None


async def test_it_turns_nothing_on(notifying_world: World) -> None:
    """For a device that is not there, or that never had them."""
    await _reconnect(notifying_world)
    device = await register(notifying_world)
    await _reconnect(notifying_world)

    assert await settings_of(notifying_world, device) is None


async def test_who_never_turned_them_on_takes_no_address(
    notifying_world: World,
) -> None:
    """They would leave the one who did with nothing."""
    grace = (await notifying_world.admin()).ref_id
    device = await turn_on(notifying_world)
    await register(notifying_world, as_user=grace)

    await _reconnect(notifying_world, as_user=grace)

    settings = await settings_of(notifying_world, device)
    assert settings is not None
    assert settings.push_address == an_address()
