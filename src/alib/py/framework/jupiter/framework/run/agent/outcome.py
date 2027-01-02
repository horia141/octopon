"""How a turn of an agent ended."""

from typing import Literal

from jupiter.framework.run.agent.turn_end import AgentTurnEnd
from jupiter.framework.value import CompositeValue, value


@value
class AgentOutcome(CompositeValue):
    """How a turn of an agent ended, and what it took."""

    end: AgentTurnEnd
    # What went wrong, for who looks into it. Empty if nothing did.
    problem: str
    # Of this turn alone.
    cost_usd: float
    kind: Literal["agent-outcome"] = "agent-outcome"

    @staticmethod
    def failed(problem: str) -> "AgentOutcome":
        """The agent broke, and could not even say what it took."""
        return AgentOutcome(end=AgentTurnEnd.FAILED, problem=problem, cost_usd=0)
