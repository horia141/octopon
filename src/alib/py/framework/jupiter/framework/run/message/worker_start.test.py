"""Tests for what a worker starts with."""

from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.message.command_given import RunCommandGiven
from jupiter.framework.run.message.worker_start import RunWorkerStart
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.testing.sample_run_world import there_and_back


def test_it_has_all_that_the_run_was_told() -> None:
    """Also after it was carried."""
    start = RunWorkerStart(
        epoch=2,
        use_case="ReviewBookUseCase",
        brief=RunPayload('{"wish": "be kind"}'),
        session_id="a-session",
        cost_left_usd=1.5,
        commands=[
            RunCommandGiven(2, number, RunCommandKind.SAY, "Hello", None)
            for number in (4, 5)
        ],
    )

    assert there_and_back(start) == start
