"""Tests for finding out how ThoughtForge looks for somebody."""

from octopon.core.testing.world import World
from octopon.core.users.sub.web_ui_settings.color_scheme import ColorScheme
from octopon.core.users.sub.web_ui_settings.use_case.load import (
    LoadWebUiSettingsArgs,
    LoadWebUiSettingsUseCase,
)


async def test_whoever_signs_up_has_settings(world: World) -> None:
    """They follow the device to start with."""
    result = await world.execute(LoadWebUiSettingsUseCase, LoadWebUiSettingsArgs())

    assert result.web_ui_settings.user.ref_id == world.user_ref_id
    assert result.web_ui_settings.color_scheme == ColorScheme.SYSTEM
