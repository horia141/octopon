"""Tests for the end of a turn."""

from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.run.message.turn_ended import RunTurnEnded
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.testing.sample_run_world import there_and_back


def test_it_can_be_without_a_result() -> None:
    """Something can come out of a turn that failed, or nothing."""
    with_result = RunTurnEnded(
        AgentOutcome.failed("broke"), RunPayload("{}"), "All of it"
    )
    without_result = RunTurnEnded(AgentOutcome.failed("broke"), None, None)

    assert there_and_back(with_result) == with_result
    assert there_and_back(without_result) == without_result
