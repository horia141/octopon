"""Tests for saying something in a quick edit."""

from octopon.core.builder.sub.quick_edit.status import QuickEditStatus
from octopon.core.builder.sub.quick_edit.text import QuickEditText
from octopon.core.builder.sub.quick_edit.use_case.say import (
    SayToQuickEditArgs,
    SayToQuickEditUseCase,
)
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


async def test_any_member_can_have_it_go_on(world: World) -> None:
    """Not only who started it."""
    edit = await AppToEdit.make(world)
    grace = (await world.grace()).ref_id
    await world.add_member(edit.organisation, grace)
    ref_id = await edit.start()
    await edit.work(ref_id)

    await world.execute(
        SayToQuickEditUseCase,
        SayToQuickEditArgs(
            organisation_ref_id=edit.organisation,
            ref_id=ref_id,
            text=QuickEditText("And red"),
        ),
        as_user=grace,
    )

    assert (await edit.load(ref_id)).status == QuickEditStatus.WAITING
    start = await edit.begin_work(ref_id)
    assert [it.text for it in start.commands] == ["And red"]
    assert start.session_id == "a-session"
