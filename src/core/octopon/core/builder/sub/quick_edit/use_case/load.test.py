"""Tests for loading a quick edit."""

import pytest
from jupiter.framework.storage.repository import EntityNotFoundError
from octopon.core.builder.sub.quick_edit.use_case.load import (
    LoadQuickEditArgs,
    LoadQuickEditUseCase,
)
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


async def test_it_says_how_far_it_is_and_what_going_on_costs(world: World) -> None:
    """The second is what the instance says."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()

    result = await world.execute(
        LoadQuickEditUseCase,
        LoadQuickEditArgs(organisation_ref_id=edit.organisation, ref_id=ref_id),
    )

    assert (str(result.quick_edit.wish), result.more_cost_usd) == ("Make it blue", 5.0)
    assert str(result.quick_edit.started_by) == "Ada"


async def test_one_of_another_organisation_is_not_there(world: World) -> None:
    """Also for a member of both."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    other = await world.create_organisation("Looms")
    with pytest.raises(EntityNotFoundError):
        await AppToEdit(world, other, edit.app).load(ref_id)
