"""Tests for sending a test notification."""

import pytest
from jupiter.framework.errors import InputValidationError
from jupiter.framework.storage.repository import EntityNotFoundError
from octopon.core.notifications.push_answer import PushAnswer
from octopon.core.notifications.testing.builders import (
    an_address,
    settings_of,
    turn_on,
)
from octopon.core.notifications.use_case.send_test import (
    SendTestNotificationArgs,
    SendTestNotificationUseCase,
)
from octopon.core.testing.world import World
from octopon.core.users.sub.device.testing.builders import register


async def test_the_device_gets_one_and_the_user_hears_how_it_went(
    notifying_world: World,
) -> None:
    """A click on it opens ThoughtForge, as with a real one."""
    device = await turn_on(notifying_world)

    result = await notifying_world.execute(
        SendTestNotificationUseCase, SendTestNotificationArgs(device.ref_id)
    )

    assert result.answer == PushAnswer.SENT
    ((address, notification),) = notifying_world.notification_sender.sent
    assert address == an_address()
    assert str(notification.path) == "/app"


async def test_a_device_that_is_gone_is_disconnected(notifying_world: World) -> None:
    """After which it has nowhere to send another to."""
    device = await turn_on(notifying_world)
    notifying_world.notification_sender.answers = [PushAnswer.DEVICE_GONE]
    args = SendTestNotificationArgs(device.ref_id)

    result = await notifying_world.execute(SendTestNotificationUseCase, args)

    assert result.answer == PushAnswer.DEVICE_GONE
    settings = await settings_of(notifying_world, device)
    assert settings is not None
    assert settings.push_address is None
    with pytest.raises(InputValidationError, match="are off"):
        await notifying_world.execute(SendTestNotificationUseCase, args)


async def test_a_device_without_notifications_gets_none(notifying_world: World) -> None:
    """Nor does the one of another."""
    grace = (await notifying_world.admin()).ref_id
    device = await register(notifying_world)

    with pytest.raises(InputValidationError, match="are off"):
        await notifying_world.execute(
            SendTestNotificationUseCase, SendTestNotificationArgs(device.ref_id)
        )
    with pytest.raises(EntityNotFoundError):
        await notifying_world.execute(
            SendTestNotificationUseCase,
            SendTestNotificationArgs(device.ref_id),
            as_user=grace,
        )
