"""Tests for something that the worker of a run said."""

import pytest
from jupiter.framework.run.agent.outcome import AgentOutcome
from jupiter.framework.run.agent.plan import AgentPlan
from jupiter.framework.run.agent.question import AgentQuestion
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.agent.tool_use import AgentToolUse
from jupiter.framework.run.agent.writing import AgentWriting
from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.run.message.command_changed import RunCommandChanged
from jupiter.framework.run.message.event import RunEvent, RunHappening
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.turn_ended import RunTurnEnded
from jupiter.framework.run.message.worker_sign import RunWorkerSign
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from jupiter.framework.testing.sample_run_world import there_and_back


@pytest.mark.parametrize(
    ("what", "is_kept"),
    [
        (AgentWriting("Hel"), False),
        (AgentSaid("Hello"), True),
        (AgentToolUse("1", "Read", "README.md", output=None), True),
        (AgentPlan([]), True),
        (AgentQuestion("1", "Which color?", []), True),
        (RunCommandChanged(1, RunCommandStatus.TAKEN), True),
        (RunTurnEnded(AgentOutcome.failed("broke"), None, None), True),
        (RunWorkerSign(leaving=False), False),
    ],
)
def test_what_comes_out_is_what_went_in(what: RunHappening, is_kept: bool) -> None:
    """Some of them have the same fields, and still are not mixed up."""
    event = RunEvent(RunEventId(1, 2), DEFAULT_TEST_TIME, what)

    assert there_and_back(event) == event
    assert event.is_kept == is_kept


def test_a_long_output_is_cut_off_for_people() -> None:
    """All of it is somewhere else."""
    output = "a" * 10_001
    event = RunEvent(
        RunEventId(1, 2), DEFAULT_TEST_TIME, AgentToolUse("1", "Bash", "ls", output)
    )

    short = event.in_short()

    assert event.long_output() == output
    assert isinstance(short.what, AgentToolUse)
    assert (short.what.output, short.what.cut_off) == ("a" * 10_000, True)
    assert short.long_output() is None


@pytest.mark.parametrize("output", [None, "", "a" * 10_000])
def test_an_output_that_is_not_long_goes_along(output: str | None) -> None:
    """That is most of them."""
    event = RunEvent(
        RunEventId(1, 2), DEFAULT_TEST_TIME, AgentToolUse("1", "Bash", "ls", output)
    )

    assert event.in_short() == event
    assert event.long_output() is None


def test_what_came_out_is_not_for_people() -> None:
    """It is for the use case, and what the agent remembers for the next worker."""
    outcome = AgentOutcome.failed("broke")
    event = RunEvent(
        RunEventId(1, 2),
        DEFAULT_TEST_TIME,
        RunTurnEnded(outcome, RunPayload("{}"), memory="All of it"),
    )

    assert event.in_short().what == RunTurnEnded(outcome, None, None)
