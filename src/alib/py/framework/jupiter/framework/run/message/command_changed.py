"""What became of something that a run was told."""

from typing import Literal

from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.value import CompositeValue, value


@value
class RunCommandChanged(CompositeValue):
    """What became of something that a run was told."""

    number: int
    status: RunCommandStatus
    kind: Literal["run-command-changed"] = "run-command-changed"
