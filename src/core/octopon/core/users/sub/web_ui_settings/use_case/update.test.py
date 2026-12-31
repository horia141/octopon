"""Tests for changing how ThoughtForge looks for somebody."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.update_action import UpdateAction
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.sub.web_ui_settings.color_scheme import ColorScheme
from octopon.core.users.sub.web_ui_settings.root import WebUiSettings
from octopon.core.users.sub.web_ui_settings.use_case.load import (
    LoadWebUiSettingsArgs,
    LoadWebUiSettingsUseCase,
)
from octopon.core.users.sub.web_ui_settings.use_case.update import (
    UpdateWebUiSettingsArgs,
    UpdateWebUiSettingsUseCase,
)


async def _settings(world: World, as_user: EntityId | None = None) -> WebUiSettings:
    result = await world.execute(
        LoadWebUiSettingsUseCase, LoadWebUiSettingsArgs(), as_user=as_user
    )
    return result.web_ui_settings


async def test_changes_only_what_it_is_told_to_and_only_theirs(world: World) -> None:
    """The rest, and everybody else, stays as they were."""
    bob = await world.sign_up(EmailAddress("bob@example.com"))

    await world.execute(
        UpdateWebUiSettingsUseCase,
        UpdateWebUiSettingsArgs(
            color_scheme=UpdateAction.change_to(ColorScheme.LIGHT),
            use_expanded_rail=UpdateAction.do_nothing(),
        ),
    )

    assert (await _settings(world)).color_scheme == ColorScheme.LIGHT
    assert not (await _settings(world)).use_expanded_rail
    assert (await _settings(world, bob)).color_scheme == ColorScheme.SYSTEM
