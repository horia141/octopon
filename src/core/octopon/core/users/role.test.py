"""Tests for the role of a user on the instance."""

from octopon.core.users.role import UserRole


def test_the_values_are_what_the_web_ui_and_the_database_know() -> None:
    """Changing one needs a migration."""
    assert [str(it.value) for it in UserRole] == ["standard", "admin"]
