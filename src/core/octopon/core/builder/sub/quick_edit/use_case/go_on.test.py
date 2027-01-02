"""Tests for going on with a quick edit that reached its limit."""

import pytest
from jupiter.framework.errors import InputValidationError
from jupiter.framework.run.agent.turn_end import AgentTurnEnd
from octopon.core.builder.sub.quick_edit.status import QuickEditStatus
from octopon.core.builder.sub.quick_edit.text import QuickEditText
from octopon.core.builder.sub.quick_edit.use_case.go_on import (
    GoOnWithQuickEditArgs,
    GoOnWithQuickEditUseCase,
)
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


@pytest.mark.parametrize(
    ("text", "told"), [(None, "Go on"), (QuickEditText("Only blue"), "Only blue")]
)
async def test_it_can_cost_as_much_again(
    world: World, text: QuickEditText | None, told: str
) -> None:
    """Whether or not there is something to say about that."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    start = await edit.begin_work(ref_id)
    await edit.end_work(ref_id, start, end=AgentTurnEnd.AT_LIMIT, cost_usd=5.25)
    assert (await edit.load(ref_id)).status == QuickEditStatus.AT_LIMIT
    with pytest.raises(InputValidationError, match="reached the limit"):
        await edit.say(ref_id)

    await world.execute(
        GoOnWithQuickEditUseCase,
        GoOnWithQuickEditArgs(
            organisation_ref_id=edit.organisation, ref_id=ref_id, text=text
        ),
    )

    assert (await edit.load(ref_id)).cost_limit_usd == 10.25
    start = await edit.begin_work(ref_id)
    assert [it.text for it in start.commands] == [told]
    assert start.cost_left_usd == 5.0
