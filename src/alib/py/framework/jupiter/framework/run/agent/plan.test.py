"""Tests for what an agent is working through."""

from jupiter.framework.run.agent.plan import AgentPlan
from jupiter.framework.run.agent.plan_step import AgentPlanStep
from jupiter.framework.testing.sample_run_world import there_and_back


def test_the_steps_stay_in_order() -> None:
    """Also after it was carried."""
    plan = AgentPlan(
        [
            AgentPlanStep(what=what, started=False, done=False)
            for what in ("Second", "First")
        ]
    )

    assert there_and_back(plan) == plan
