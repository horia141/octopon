"""Tests for what people see of quick edits."""

from octopon.core.archival_reason import OctoponArchivalReason
from octopon.core.builder.sub.quick_edit.service.summarise import (
    SummariseQuickEditsService,
)
from octopon.core.builder.sub.quick_edit.status import QuickEditStatus
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World
from octopon.core.users.public import User


async def test_each_says_who_started_it(world: World) -> None:
    """In the order that was asked for, and also if they closed their account."""
    edit = await AppToEdit.make(world)
    grace = await world.grace()
    await world.add_member(edit.organisation, grace.ref_id)
    first = await edit.start("Make it blue")
    await edit.work(first)
    await edit.discard(first)
    second = await edit.start("Make it red", as_user=grace.ref_id)
    async with world.uow() as uow:
        await uow.get_for(User).save(
            grace.mark_archived(world.domain_context(), OctoponArchivalReason.USER)
        )
        entities = [await edit.entity(it) for it in (second, first)]

        summaries = await SummariseQuickEditsService().do_it(uow, entities)

    assert [(str(it.started_by), str(it.wish), it.cost_usd) for it in summaries] == [
        ("Grace", "Make it red", 0),
        ("Ada", "Make it blue", 0.5),
    ]


async def test_there_can_be_none(world: World) -> None:
    """Then there is nothing to see."""
    async with world.uow() as uow:
        assert await SummariseQuickEditsService().do_it(uow, []) == []


async def test_one_can_be_over_since_it_was_loaded(world: World) -> None:
    """As when somebody discards what another one is about to see."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    await edit.work(ref_id)
    while_open = await edit.entity(ref_id)
    await edit.discard(ref_id)

    async with world.uow() as uow:
        [summary] = await SummariseQuickEditsService().do_it(uow, [while_open])

    assert summary.status == QuickEditStatus.DISCARDED
