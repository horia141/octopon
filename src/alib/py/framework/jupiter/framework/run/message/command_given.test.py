"""Tests for something that a worker is to have its agent do."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.command import RunCommand
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.message.command_given import RunCommandGiven
from jupiter.framework.testing.sample_context import sample_ctx


def test_it_has_what_the_worker_needs_of_a_command() -> None:
    """Who said it is not for the worker."""
    command = RunCommand.new_run_command(
        sample_ctx(),
        run_ref_id=EntityId("1"),
        number=2,
        user_ref_id=EntityId("7"),
        kind=RunCommandKind.ANSWER,
        text="Blue",
        question_id="question-1",
    )

    assert RunCommandGiven.of(command, epoch=3) == RunCommandGiven(
        epoch=3,
        number=2,
        what=RunCommandKind.ANSWER,
        text="Blue",
        question_id="question-1",
    )
