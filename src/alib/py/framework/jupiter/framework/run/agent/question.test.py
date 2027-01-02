"""Tests for something that an agent has to know."""

from jupiter.framework.run.agent.question import AgentQuestion
from jupiter.framework.testing.sample_run_world import there_and_back


def test_it_can_have_choices() -> None:
    """Also after it was carried."""
    question = AgentQuestion("1", "Which color?", ["Red", "Blue"])

    assert there_and_back(question) == question
