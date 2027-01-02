"""Something that an agent did."""

from typing import Literal

from jupiter.framework.value import CompositeValue, value


@value
class AgentToolUse(CompositeValue):
    """Something that an agent did, such as reading a file or running a command.

    It comes twice with the same id: when it starts, and with the output once it is over.
    """

    tool_use_id: str
    tool: str
    # What it was used on, in a line.
    about: str
    # Not there before it is over.
    output: str | None
    failed: bool = False
    # The output is only its start, as all of it is long.
    cut_off: bool = False
    kind: Literal["agent-tool-use"] = "agent-tool-use"
