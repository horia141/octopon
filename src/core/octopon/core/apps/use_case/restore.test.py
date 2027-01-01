"""Tests for restoring an archived app."""

from octopon.core.apps.use_case.find import FindAppsArgs, FindAppsUseCase
from octopon.core.apps.use_case.restore import RestoreAppArgs, RestoreAppUseCase
from octopon.core.testing.world import World


async def test_an_archived_app_is_back(world: World) -> None:
    """Also when two people do it, one after the other."""
    organisation = await world.create_organisation()
    app = await world.create_app(organisation, archived=True)

    for _ in range(2):
        await world.execute(
            RestoreAppUseCase,
            RestoreAppArgs(organisation_ref_id=organisation, ref_id=app),
        )

    result = await world.execute(
        FindAppsUseCase,
        FindAppsArgs(organisation_ref_id=organisation, allow_archived=False),
    )
    assert [found.ref_id for found in result.apps] == [app]
