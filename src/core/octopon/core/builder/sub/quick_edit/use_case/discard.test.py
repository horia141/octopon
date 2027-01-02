"""Tests for discarding a quick edit."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.builder.sub.quick_edit.status import QuickEditStatus
from octopon.core.builder.sub.quick_edit.use_case.follow import (
    FollowQuickEditArgs,
    FollowQuickEditUseCase,
)
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


async def test_its_files_go_and_what_was_said_stays(world: World) -> None:
    """The app is as it was."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    with pytest.raises(InputValidationError, match="Stop it first"):
        await edit.discard(ref_id)
    await edit.work(ref_id, a_txt="a")
    assert await edit.is_remembered(ref_id)

    await edit.discard(ref_id)

    assert (await edit.load(ref_id)).status == QuickEditStatus.DISCARDED
    assert not await edit.is_remembered(ref_id)
    assert len(await edit.history()) == 1
    key = (await edit.app_entity()).source_key
    assert await world.ports.need_app_source().find_branches(key) == []
    news = await world.execute(
        FollowQuickEditUseCase,
        FollowQuickEditArgs(
            organisation_ref_id=edit.organisation, ref_id=ref_id, after=None
        ),
    )
    assert news.events
    with pytest.raises(InputValidationError, match="is over"):
        await edit.discard(ref_id)
