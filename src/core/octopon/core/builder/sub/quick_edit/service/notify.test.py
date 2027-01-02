"""Tests for telling somebody how a quick edit is."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.agent.turn_end import AgentTurnEnd
from octopon.core.notifications.testing.builders import turn_on
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World
from octopon.core.users.public import Membership


def _sent(notifying_world: World) -> list[str]:
    return [it.text for _, it in notifying_world.notification_sender.sent]


async def test_whoever_asked_for_it_is_told_that_it_is_ready(
    notifying_world: World,
) -> None:
    """It has the app and the page to open, and nothing of what was asked."""
    await turn_on(notifying_world)
    edit = await AppToEdit.make(notifying_world)
    ref_id = await edit.start("Make it blue")

    await edit.work(ref_id)

    [(_, notification)] = notifying_world.notification_sender.sent
    assert notification.title == str((await edit.app_entity()).name)
    assert notification.text == "It is ready to look at"
    assert str(notification.path) == (
        f"/app/organisations/{edit.organisation}/apps/{edit.app}/quick-edits/{ref_id}"
    )
    assert notification.expires_at > notifying_world.time.get_current_time()


@pytest.mark.parametrize(
    ("end", "text"),
    [
        (AgentTurnEnd.AT_LIMIT, "It reached its limit"),
        (AgentTurnEnd.FAILED, "Something went wrong"),
    ],
)
async def test_they_are_told_what_keeps_it(
    notifying_world: World, end: AgentTurnEnd, text: str
) -> None:
    """Without the problem itself."""
    await turn_on(notifying_world)
    edit = await AppToEdit.make(notifying_world)
    ref_id = await edit.start()

    await edit.end_work(
        ref_id, await edit.begin_work(ref_id), end=end, problem="No such color"
    )

    assert _sent(notifying_world) == [text]


async def test_they_are_told_of_a_question(notifying_world: World) -> None:
    """Without the question itself."""
    await turn_on(notifying_world)
    edit = await AppToEdit.make(notifying_world)

    await edit.begin_work(await edit.start(), question="Which blue?")

    assert _sent(notifying_world) == ["It has a question"]


async def test_who_left_the_organisation_is_not_told(
    notifying_world: World, caplog: pytest.LogCaptureFixture
) -> None:
    """It is not theirs to see any more."""
    grace = (await notifying_world.grace()).ref_id
    await turn_on(notifying_world, as_user=grace)
    edit = await AppToEdit.make(notifying_world)
    await notifying_world.add_member(edit.organisation, grace)
    ref_id = await edit.start(as_user=grace)
    await _leave(notifying_world, edit.organisation, grace)

    await edit.work(ref_id)

    assert _sent(notifying_world) == []
    assert "Could not tell" not in caplog.text


async def _leave(world: World, organisation: EntityId, user_ref_id: EntityId) -> None:
    async with world.uow() as uow:
        [membership] = await uow.get_for(Membership).find_all_generic(
            parent_ref_id=organisation, user_ref_id=[user_ref_id]
        )
        await uow.get_for(Membership).remove(world.domain_context(), membership.ref_id)
