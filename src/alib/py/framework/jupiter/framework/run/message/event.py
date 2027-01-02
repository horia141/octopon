"""Something that the worker of a run said."""

from dataclasses import replace
from typing import Final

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

# In letters. It is some screens of text, and more than most commands say.
_LONG_OUTPUT: Final[int] = 10_000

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

    def long_output(self) -> str | None:
        """All of the output of a tool, if that is too long to go along with the event."""
        if (
            isinstance(self.what, AgentToolUse)
            and self.what.output is not None
            and len(self.what.output) > _LONG_OUTPUT
        ):
            return self.what.output
        return None

    def in_short(self) -> "RunEvent":
        """This event, as it is for people.

        It has only the start of a long output, and not what came out of the agent and what it
        remembers. Others take those over before the event is saved.
        """
        what: RunHappening = self.what
        if isinstance(what, AgentToolUse) and (output := self.long_output()):
            what = replace(what, output=output[:_LONG_OUTPUT], cut_off=True)
        elif isinstance(what, RunTurnEnded):
            what = replace(what, result=None, memory=None)
        return replace(self, what=what)
