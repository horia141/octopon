"""Tests for what every agent is."""

import pytest
from jupiter.framework.run.agent.agent import Agent, AgentConversation


@pytest.mark.parametrize("the_type", [Agent, AgentConversation])
def test_there_is_none_without_a_way_to_do_the_work(the_type: type) -> None:
    """Each kind of agent brings its own."""
    with pytest.raises(TypeError, match="abstract"):
        the_type()
