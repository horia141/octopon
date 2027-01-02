"""Tests for how an agent is set up."""

from jupiter.framework.run.agent.options import AgentOptions


def test_it_has_instructions() -> None:
    """They are for all that the agent is told."""
    assert AgentOptions(instructions="Be brief.").instructions == "Be brief."
