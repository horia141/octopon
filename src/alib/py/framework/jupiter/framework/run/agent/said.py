"""Something that an agent said."""

from typing import Literal

from jupiter.framework.value import CompositeValue, value


@value
class AgentSaid(CompositeValue):
    """Something that an agent said, all of it."""

    text: str
    # It stopped in the middle.
    cut_off: bool = False
    kind: Literal["agent-said"] = "agent-said"
