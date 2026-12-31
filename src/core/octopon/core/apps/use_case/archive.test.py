"""Tests for archiving an app."""

from octopon.core.apps.use_case.archive import ArchiveAppArgs, ArchiveAppUseCase
from octopon.core.apps.use_case.load import LoadAppArgs, LoadAppUseCase
from octopon.core.testing.world import World


async def test_an_app_is_archived(world: World) -> None:
    """Also when two people do it, one after the other."""
    organisation = await world.create_organisation()
    app = await world.create_app(organisation)

    for _ in range(2):
        await world.execute(
            ArchiveAppUseCase,
            ArchiveAppArgs(organisation_ref_id=organisation, ref_id=app),
        )

    result = await world.execute(
        LoadAppUseCase, LoadAppArgs(organisation_ref_id=organisation, ref_id=app)
    )
    assert result.app.archived
