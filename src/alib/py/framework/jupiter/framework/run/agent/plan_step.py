"""Something on the list of an agent."""

from jupiter.framework.value import CompositeValue, value


@value
class AgentPlanStep(CompositeValue):
    """Something on the list of what an agent is working through."""

    what: str
    started: bool
    done: bool
