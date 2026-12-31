"""Tests for how ThoughtForge looks for a user."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.update_action import UpdateAction
from octopon.core.testing.config import make_domain_context
from octopon.core.users.sub.web_ui_settings.color_scheme import ColorScheme
from octopon.core.users.sub.web_ui_settings.root import WebUiSettings


def test_somebody_new_follows_their_device_and_has_a_narrow_menu() -> None:
    """Until they say otherwise, about one thing at a time."""
    ctx = make_domain_context()
    settings = WebUiSettings.new_web_ui_settings(ctx, EntityId("1"))
    assert settings.color_scheme == ColorScheme.SYSTEM
    assert not settings.use_expanded_rail

    dark = settings.update(
        ctx,
        color_scheme=UpdateAction.change_to(ColorScheme.DARK),
        use_expanded_rail=UpdateAction.do_nothing(),
    )
    assert dark.color_scheme == ColorScheme.DARK
    assert not dark.use_expanded_rail

    wide = dark.update(
        ctx,
        color_scheme=UpdateAction.do_nothing(),
        use_expanded_rail=UpdateAction.change_to(True),
    )
    assert wide.color_scheme == ColorScheme.DARK
    assert wide.use_expanded_rail
