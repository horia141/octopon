"""Tests for finding the quick edits of an app."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.storage.repository import EntityNotFoundError
from octopon.core.builder.sub.quick_edit.use_case.find import (
    FindQuickEditsArgs,
    FindQuickEditsUseCase,
)
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


async def _find(edit: AppToEdit, as_user: EntityId | None = None) -> list[str]:
    result = await edit.world.execute(
        FindQuickEditsUseCase,
        FindQuickEditsArgs(organisation_ref_id=edit.organisation, app_ref_id=edit.app),
        as_user=as_user,
    )
    return [f"{it.wish}: {it.status.value}" for it in result.quick_edits]


async def test_the_open_one_is_first_and_then_the_newest(world: World) -> None:
    """Only those of this app."""
    edit = await AppToEdit.make(world)
    assert await _find(edit) == []
    for wish in ("First", "Second"):
        ref_id = await edit.start(wish)
        await edit.work(ref_id)
        await edit.discard(ref_id)
    await edit.start("Third")
    other = await world.create_app(edit.organisation, "Shop")
    await AppToEdit(world, edit.organisation, other).start("Other")

    assert await _find(edit) == [
        "Third: waiting",
        "Second: discarded",
        "First: discarded",
    ]


async def test_only_members_find_them(world: World) -> None:
    """To anybody else there is no such app."""
    edit = await AppToEdit.make(world)
    with pytest.raises(EntityNotFoundError):
        await _find(edit, as_user=(await world.grace()).ref_id)
