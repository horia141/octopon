"""Tests for something that an agent said."""

from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.testing.sample_run_world import there_and_back


def test_it_is_all_of_it_unless_it_says_otherwise() -> None:
    """Most of what an agent says it finishes."""
    assert not AgentSaid("Hello").cut_off
    assert there_and_back(AgentSaid("Hel", cut_off=True)).cut_off
