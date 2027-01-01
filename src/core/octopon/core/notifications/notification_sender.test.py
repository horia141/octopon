"""Tests for what everything that sends notifications is."""

import pytest
from octopon.core.notifications.notification_sender import NotificationSender


def test_a_sender_has_to_say_how_it_sends() -> None:
    """There is none that does nothing by accident."""
    with pytest.raises(TypeError, match="send"):
        NotificationSender()  # type: ignore[abstract]
