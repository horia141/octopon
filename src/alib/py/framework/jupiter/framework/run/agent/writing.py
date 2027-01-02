"""The next words of an agent."""

from typing import Literal

from jupiter.framework.value import CompositeValue, value


@value
class AgentWriting(CompositeValue):
    """The next words of something that an agent is about to have said.

    It is only for those who watch. All of it comes as what the agent said, after it.
    """

    text: str
    kind: Literal["agent-writing"] = "agent-writing"
