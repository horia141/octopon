"""Tests for loading what a quick edit changed."""

from octopon.core.builder.sub.quick_edit.use_case.load_diff import (
    LoadQuickEditDiffArgs,
    LoadQuickEditDiffUseCase,
)
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


async def test_it_says_what_is_different_and_how(world: World) -> None:
    """Once the agent finished something, and until it is over."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    assert await edit.changed(ref_id) == []
    await edit.work(ref_id, a_txt="a\n")

    result = await world.execute(
        LoadQuickEditDiffUseCase,
        LoadQuickEditDiffArgs(organisation_ref_id=edit.organisation, ref_id=ref_id),
    )
    [file] = result.files
    assert (file.change.value, file.lines) == ("added", "@@ -0,0 +1 @@\n+a")

    await edit.accept(ref_id)
    assert await edit.changed(ref_id) == []
