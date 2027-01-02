"""Tests for why an agent is not working any more."""

from jupiter.framework.run.agent.turn_end import AgentTurnEnd


def test_each_has_a_name_of_its_own() -> None:
    """They are saved by it."""
    assert AgentTurnEnd.get_all_values() == [
        "done",
        "stopped",
        "asked",
        "at-limit",
        "failed",
    ]
