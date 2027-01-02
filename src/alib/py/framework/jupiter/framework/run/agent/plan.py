"""What an agent is working through."""

from typing import Literal

from jupiter.framework.run.agent.plan_step import AgentPlanStep
from jupiter.framework.value import CompositeValue, value


@value
class AgentPlan(CompositeValue):
    """What an agent is working through. Each one replaces the one before it."""

    steps: list[AgentPlanStep]
    kind: Literal["agent-plan"] = "agent-plan"
