"""The agent of a run is not working any more."""

from typing import Literal

from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.value import CompositeValue, value


@value
class RunTurnEnded(CompositeValue):
    """The agent of a run is not working any more, and this is what came out."""

    outcome: AgentOutcome
    # Not there if getting at it failed, and for those who only follow the run.
    result: RunPayload | None
    # What the agent needs for going on later. Not there for the same reasons.
    memory: str | None
    kind: Literal["run-turn-ended"] = "run-turn-ended"
