"""Tests for loading an app."""

import pytest
from jupiter.framework.storage.repository import EntityNotFoundError
from octopon.core.apps.use_case.load import LoadAppArgs, LoadAppUseCase
from octopon.core.testing.world import World


@pytest.mark.parametrize("archived", [False, True])
async def test_loads_an_app(world: World, archived: bool) -> None:
    """Archived or not."""
    organisation = await world.create_organisation()
    app = await world.create_app(organisation, "Groceries", archived=archived)

    result = await world.execute(
        LoadAppUseCase, LoadAppArgs(organisation_ref_id=organisation, ref_id=app)
    )

    assert result.app.ref_id == app
    assert result.app.archived == archived


async def test_an_app_of_another_organisation_does_not_exist(world: World) -> None:
    """Even for who is in both, as they asked for it in this one."""
    organisation = await world.create_organisation()
    elsewhere = await world.create_app(await world.create_organisation("Another"))

    with pytest.raises(EntityNotFoundError):
        await world.execute(
            LoadAppUseCase,
            LoadAppArgs(organisation_ref_id=organisation, ref_id=elsewhere),
        )
