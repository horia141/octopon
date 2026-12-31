"""Tests for the color scheme."""

from octopon.core.users.sub.web_ui_settings.color_scheme import ColorScheme


def test_the_values_are_what_the_web_ui_and_the_database_know() -> None:
    """Changing one needs a migration."""
    assert [str(it.value) for it in ColorScheme] == ["system", "light", "dark"]
