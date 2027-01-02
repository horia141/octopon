"""Tests for something that an agent did."""

from jupiter.framework.run.agent.tool_use import AgentToolUse
from jupiter.framework.testing.sample_run_world import there_and_back


def test_no_output_is_not_an_empty_one() -> None:
    """One is from a tool that still works, and the other from one that said nothing."""
    started = AgentToolUse("1", "Bash", "ls", output=None)
    over = AgentToolUse("1", "Bash", "ls", output="")

    assert there_and_back(started).output is None
    assert there_and_back(over).output == ""
