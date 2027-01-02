"""Something that the worker of a run said."""

from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.run.agent.plan import AgentPlan
from jupiter.framework.run.agent.question import AgentQuestion
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.agent.tool_use import AgentToolUse
from jupiter.framework.run.agent.writing import AgentWriting
from jupiter.framework.run.message.command_changed import RunCommandChanged
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.turn_ended import RunTurnEnded
from jupiter.framework.run.message.worker_sign import RunWorkerSign
from jupiter.framework.value import CompositeValue, value

# They are told apart by their kind.
RunHappening = (
    AgentWriting
    | AgentSaid
    | AgentToolUse
    | AgentPlan
    | AgentQuestion
    | RunCommandChanged
    | RunTurnEnded
    | RunWorkerSign
)


@value
class RunEvent(CompositeValue):
    """Something that the worker of a run said, with its place in the run."""

    event_id: RunEventId
    time: Timestamp
    what: RunHappening

    @property
    def is_kept(self) -> bool:
        """Whether it is saved, and not only for those who watch right now."""
        return not isinstance(self.what, AgentWriting | RunWorkerSign)
