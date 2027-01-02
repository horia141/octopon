"""Tests for archiving an app."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.use_case.archive import ArchiveAppArgs, ArchiveAppUseCase
from octopon.core.apps.use_case.load import LoadAppArgs, LoadAppUseCase
from octopon.core.testing.app_to_edit import AppToEdit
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


async def test_an_app_that_somebody_changes_is_not_archived(world: World) -> None:
    """They have to decide about that first."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    args = ArchiveAppArgs(organisation_ref_id=edit.organisation, ref_id=edit.app)
    with pytest.raises(InputValidationError, match="Accept or discard"):
        await world.execute(ArchiveAppUseCase, args)

    await edit.work(ref_id)
    await edit.discard(ref_id)
    await world.execute(ArchiveAppUseCase, args)

    assert (await edit.app_entity()).archived
