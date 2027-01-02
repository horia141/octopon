"""Something that an agent has to know."""

from typing import Literal

from jupiter.framework.value import CompositeValue, value


@value
class AgentQuestion(CompositeValue):
    """Something that an agent has to know before it can go on."""

    question_id: str
    text: str
    # What the agent thinks the answer could be. It can always be something else.
    choices: list[str]
    kind: Literal["agent-question"] = "agent-question"
