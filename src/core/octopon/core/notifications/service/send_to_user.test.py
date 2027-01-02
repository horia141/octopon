"""Tests for sending a notification to a user."""

from octopon.core.notifications.push_answer import PushAnswer
from octopon.core.notifications.service.send_to_user import SendToUserService
from octopon.core.notifications.testing.builders import (
    a_notification,
    an_address,
    settings_of,
    switch,
    turn_on,
)
from octopon.core.testing.world import World
from octopon.core.users.sub.device.testing.builders import ANOTHER_BROWSER


async def _send(notifying_world: World) -> None:
    await SendToUserService(
        notifying_world.ports.domain_storage_engine, notifying_world.notification_sender
    ).do_it(
        notifying_world.domain_context(), notifying_world.user_ref_id, a_notification()
    )


async def test_it_goes_to_all_devices_of_the_user(notifying_world: World) -> None:
    """And to nobody else's."""
    grace = (await notifying_world.grace()).ref_id
    await turn_on(notifying_world, "one")
    await turn_on(notifying_world, "two", ANOTHER_BROWSER)
    await turn_on(notifying_world, "three", as_user=grace)

    await _send(notifying_world)

    assert {it for it, _ in notifying_world.notification_sender.sent} == {
        an_address("one"),
        an_address("two"),
    }


async def test_it_does_not_go_where_they_are_off(notifying_world: World) -> None:
    """Nor where there is nowhere to send them to."""
    off = await turn_on(notifying_world, "one")
    await switch(notifying_world, off, is_on=False)
    gone = await turn_on(notifying_world, "two", ANOTHER_BROWSER)
    notifying_world.notification_sender.answers = [PushAnswer.DEVICE_GONE]
    await _send(notifying_world)
    settings = await settings_of(notifying_world, gone)
    assert settings is not None
    assert settings.push_address is None

    await _send(notifying_world)

    assert len(notifying_world.notification_sender.sent) == 1
