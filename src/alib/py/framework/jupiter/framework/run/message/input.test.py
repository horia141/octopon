"""Tests for something that the server tells a worker."""

import pytest
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.message.command_given import RunCommandGiven
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.events_saved import RunEventsSaved
from jupiter.framework.run.message.input import RunInput
from jupiter.framework.run.message.worker_start import RunWorkerStart
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.testing.sample_run_world import there_and_back


@pytest.mark.parametrize(
    "what",
    [
        RunWorkerStart(1, "ReviewBookUseCase", RunPayload("{}"), None, 1.0, []),
        RunCommandGiven(1, 1, RunCommandKind.STOP, "", None),
        RunEventsSaved(RunEventId(1, 1)),
    ],
)
def test_what_comes_out_is_what_went_in(
    what: RunWorkerStart | RunCommandGiven | RunEventsSaved,
) -> None:
    """They are told apart."""
    assert there_and_back(RunInput(what)) == RunInput(what)
