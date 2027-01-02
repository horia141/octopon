"""Tests for how a turn of an agent ended."""

from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.run.agent.turn_end import AgentTurnEnd
from jupiter.framework.testing.sample_run_world import there_and_back


def test_an_agent_that_broke_says_why_and_no_more() -> None:
    """What it took is not known."""
    outcome = AgentOutcome.failed("out of memory")

    assert (outcome.end, outcome.problem) == (AgentTurnEnd.FAILED, "out of memory")
    assert (outcome.cost_usd, outcome.session_id) == (0, None)
    assert there_and_back(outcome) == outcome
