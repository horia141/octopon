"""Tests for what came of a push."""

from octopon.core.notifications.push_answer import PushAnswer


def test_the_values_are_what_the_web_ui_knows() -> None:
    """It says something else for each."""
    assert [str(it.value) for it in PushAnswer] == ["sent", "device-gone", "try-again"]
