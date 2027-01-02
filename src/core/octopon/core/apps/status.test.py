"""Tests for how far an app is."""

from octopon.core.apps.status import AppStatus


def test_an_app_is_ready_or_not() -> None:
    """These are kept, so they stay what they are."""
    assert [it.value for it in AppStatus] == ["creating", "ready"]
