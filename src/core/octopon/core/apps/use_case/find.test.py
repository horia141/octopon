"""Tests for finding the apps of an organisation."""

import pytest
from octopon.core.apps.use_case.find import FindAppsArgs, FindAppsUseCase
from octopon.core.testing.world import World


@pytest.mark.parametrize(
    ("allow_archived", "found"),
    [(False, ["blog", "Shop"]), (True, ["Archive", "blog", "Shop"])],
)
async def test_finds_the_apps_by_name(
    world: World, allow_archived: bool, found: list[str]
) -> None:
    """Those of this organisation, and the archived ones only if asked for."""
    organisation = await world.create_organisation()
    for name in ("Shop", "blog"):
        await world.create_app(organisation, name)
    await world.create_app(organisation, "Archive", archived=True)
    await world.create_app(await world.create_organisation("Another"), "Not here")

    result = await world.execute(
        FindAppsUseCase,
        FindAppsArgs(organisation_ref_id=organisation, allow_archived=allow_archived),
    )

    assert [str(app.name) for app in result.apps] == found
