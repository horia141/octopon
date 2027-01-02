"""What a worker starts with."""

from typing import Literal

from jupiter.framework.run.message.command_given import RunCommandGiven
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.value import CompositeValue, value


@value
class RunWorkerStart(CompositeValue):
    """What a worker starts with. Before it, the worker does nothing."""

    epoch: int
    use_case: str
    brief: RunPayload
    # What the agent knows of the conversation so far. There if an earlier worker got to the
    # end of a turn.
    memory: str | None
    cost_left_usd: float
    # What the run was told and no worker got done, the oldest first.
    commands: list[RunCommandGiven]
    kind: Literal["run-worker-start"] = "run-worker-start"
