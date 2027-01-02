"""Tests for answering a question in a quick edit."""

import pytest
from jupiter.framework.errors import InputValidationError
from jupiter.framework.run.command import RunCommand
from jupiter.framework.run.command_kind import RunCommandKind
from octopon.core.builder.sub.quick_edit.status import QuickEditStatus
from octopon.core.builder.sub.quick_edit.text import QuickEditText
from octopon.core.builder.sub.quick_edit.use_case.answer import (
    AnswerQuickEditArgs,
    AnswerQuickEditUseCase,
)
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


async def test_the_agent_goes_on_with_an_answer(world: World) -> None:
    """If there was a question."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    args = AnswerQuickEditArgs(
        organisation_ref_id=edit.organisation,
        ref_id=ref_id,
        question_id="question-1",
        text=QuickEditText("Light blue"),
    )
    with pytest.raises(InputValidationError, match="no question"):
        await world.execute(AnswerQuickEditUseCase, args)
    await edit.begin_work(ref_id, question="Which blue?")
    assert (await edit.load(ref_id)).status == QuickEditStatus.ASKING

    await world.execute(AnswerQuickEditUseCase, args)

    async with world.uow() as uow:
        commands = await uow.get_for(RunCommand).find_all(
            (await edit.entity(ref_id)).run_ref_id
        )
    [answer] = [it for it in commands if it.kind == RunCommandKind.ANSWER]
    assert (answer.text, answer.question_id) == ("Light blue", "question-1")
