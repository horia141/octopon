"""Tests for something on the list of an agent."""

from jupiter.framework.run.agent.plan_step import AgentPlanStep
from jupiter.framework.testing.sample_run_world import there_and_back


def test_it_says_how_far_it_is() -> None:
    """Also after it was carried."""
    step = AgentPlanStep(what="Look around", started=True, done=False)

    assert there_and_back(step) == step
