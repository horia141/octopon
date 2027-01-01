"""Tests for the ways that a push gets to a device."""

from octopon.core.notifications.push_channel import PushChannel


def test_the_values_are_what_the_addresses_in_the_database_start_with() -> None:
    """Changing one needs a migration."""
    assert [str(it.value) for it in PushChannel] == ["web-push", "apple", "firebase"]
