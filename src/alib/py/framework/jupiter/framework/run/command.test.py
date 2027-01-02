"""Tests for something that a run was told."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.command import RunCommand
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.testing.sample_context import sample_ctx


def test_it_waits_until_an_agent_knows_of_it() -> None:
    """Saying what became of it changes nothing else."""
    command = RunCommand.new_run_command(
        sample_ctx(),
        run_ref_id=EntityId("1"),
        number=2,
        user_ref_id=EntityId("7"),
        kind=RunCommandKind.ANSWER,
        text="Blue",
        question_id="question-1",
    )
    assert command.status == RunCommandStatus.WAITING

    taken = command.became(sample_ctx(), RunCommandStatus.TAKEN)

    assert taken.status == RunCommandStatus.TAKEN
    assert (taken.number, taken.kind, taken.text, taken.question_id) == (
        2,
        RunCommandKind.ANSWER,
        "Blue",
        "question-1",
    )
