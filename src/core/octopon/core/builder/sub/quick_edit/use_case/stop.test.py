"""Tests for stopping the agent of a quick edit."""

from jupiter.framework.run.agent.turn_end import AgentTurnEnd
from octopon.core.builder.sub.quick_edit.status import QuickEditStatus
from octopon.core.builder.sub.quick_edit.use_case.stop import (
    StopQuickEditArgs,
    StopQuickEditUseCase,
)
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


async def test_one_that_waits_is_stopped_at_once(world: World) -> None:
    """There is no agent yet that would have to know."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()

    await world.execute(
        StopQuickEditUseCase,
        StopQuickEditArgs(organisation_ref_id=edit.organisation, ref_id=ref_id),
    )

    assert (await edit.load(ref_id)).status == QuickEditStatus.STOPPED


async def test_an_agent_says_itself_when_it_stopped(world: World) -> None:
    """Until then it still works."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    start = await edit.begin_work(ref_id)

    await world.execute(
        StopQuickEditUseCase,
        StopQuickEditArgs(organisation_ref_id=edit.organisation, ref_id=ref_id),
    )
    assert (await edit.load(ref_id)).status == QuickEditStatus.WORKING

    await edit.end_work(ref_id, start, end=AgentTurnEnd.STOPPED, files={"a_txt": "a"})
    assert (await edit.load(ref_id)).status == QuickEditStatus.STOPPED
    assert await edit.changed(ref_id) == ["a.txt"]
