"""Tests for following a quick edit."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.storage.repository import EntityNotFoundError
from octopon.core.builder.sub.quick_edit.status import QuickEditStatus
from octopon.core.builder.sub.quick_edit.use_case.follow import (
    FollowQuickEditArgs,
    FollowQuickEditResult,
    FollowQuickEditUseCase,
)
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


def _args(
    edit: AppToEdit, ref_id: EntityId, after: RunEventId | None = None
) -> FollowQuickEditArgs:
    return FollowQuickEditArgs(
        organisation_ref_id=edit.organisation, ref_id=ref_id, after=after
    )


async def _all(
    edit: AppToEdit, ref_id: EntityId, after: RunEventId | None = None
) -> list[FollowQuickEditResult]:
    stream = edit.world.stream(FollowQuickEditUseCase, _args(edit, ref_id, after))
    return [result async for result in stream]


async def test_it_has_all_that_was_said(world: World) -> None:
    """By the members, with their names, and by the agent."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    await edit.work(ref_id)
    await edit.say(ref_id, "And red")

    first = await world.execute(FollowQuickEditUseCase, _args(edit, ref_id))

    assert first.messages is not None
    assert [
        (str(it.said_by), it.kind, it.text, it.status) for it in first.messages
    ] == [
        ("Ada", RunCommandKind.START, "Make it blue", RunCommandStatus.DONE),
        ("Ada", RunCommandKind.SAY, "And red", RunCommandStatus.WAITING),
    ]
    assert AgentSaid("It is done") in [event.what for event in first.events]


async def test_it_ends_when_the_quick_edit_is_over(world: World) -> None:
    """Whoever has all but the end gets only that."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    await edit.work(ref_id)
    await edit.discard(ref_id)

    [news] = await _all(edit, ref_id)
    assert news.quick_edit is not None
    assert news.quick_edit.status == QuickEditStatus.DISCARDED
    assert news.through is not None
    assert len(news.events) > 1

    [rest] = await _all(edit, ref_id, news.events[-2].event_id)
    assert rest.events == news.events[-1:]


async def test_it_says_what_is_new_while_somebody_watches(world: World) -> None:
    """What the agent says comes alone, and how far it is only when that changes."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    start = await edit.begin_work(ref_id)
    run_ref_id = (await edit.entity(ref_id)).run_ref_id
    happened: list[QuickEditStatus | str] = []
    async for news in world.stream(FollowQuickEditUseCase, _args(edit, ref_id)):
        if news.quick_edit is not None:
            happened.append(news.quick_edit.status)
        else:
            assert news.messages is None
        happened += [
            it.what.text for it in news.events if isinstance(it.what, AgentSaid)
        ]
        if happened == [QuickEditStatus.WORKING]:
            said = RunEvent(
                RunEventId(start.epoch, 2),
                world.time.get_current_time(),
                AgentSaid("Nearly"),
            )
            await world.ports.need_run_bus().publish(run_ref_id, [said])
        elif happened[-1] == "Nearly":
            await edit.end_work(ref_id, start)
        elif QuickEditStatus.READY in happened:
            break

    assert happened[:2] == [QuickEditStatus.WORKING, "Nearly"]


async def test_the_place_is_the_last_event(world: World) -> None:
    """Which there is not before the agent said something."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    use_case = world.use_case(FollowQuickEditUseCase)

    news = await world.execute(FollowQuickEditUseCase, _args(edit, ref_id))
    assert use_case.get_place(news) is None

    await edit.begin_work(ref_id)
    news = await world.execute(FollowQuickEditUseCase, _args(edit, ref_id))
    assert use_case.get_place(news) == "1-1"


async def test_only_members_can_follow_it(world: World) -> None:
    """To anybody else there is no such quick edit."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    with pytest.raises(EntityNotFoundError):
        await world.execute(
            FollowQuickEditUseCase,
            _args(edit, ref_id),
            as_user=(await world.grace()).ref_id,
        )
