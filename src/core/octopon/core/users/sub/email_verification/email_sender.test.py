"""Tests for what every email sender is."""

import pytest
from octopon.core.users.sub.email_verification.email_sender import EmailSender


def test_a_sender_has_to_say_how_it_sends() -> None:
    """There is none that does nothing by accident."""
    with pytest.raises(TypeError, match="send_email"):
        EmailSender()  # type: ignore[abstract]
