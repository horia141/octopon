"""Tests for the next words of an agent."""

from jupiter.framework.run.agent.writing import AgentWriting
from jupiter.framework.testing.sample_run_world import there_and_back


def test_spaces_around_the_words_stay() -> None:
    """They are put together as they are."""
    assert there_and_back(AgentWriting(" there ")).text == " there "
