"""Something that a worker is to have its agent do."""

from typing import Literal

from jupiter.framework.run.command import RunCommand
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.value import CompositeValue, value


@value
class RunCommandGiven(CompositeValue):
    """Something that a worker is to have its agent do. It can come more than once."""

    # The one of the worker that it is for.
    epoch: int
    number: int
    what: RunCommandKind
    text: str
    question_id: str | None
    kind: Literal["run-command-given"] = "run-command-given"

    @staticmethod
    def of(command: RunCommand, epoch: int) -> "RunCommandGiven":
        """The message for a command that is saved."""
        return RunCommandGiven(
            epoch=epoch,
            number=command.number,
            what=command.kind,
            text=command.text,
            question_id=command.question_id,
        )
