"""Tests for how far a run is."""

from jupiter.framework.run.run import Run
from jupiter.framework.run.status import RunStatus
from jupiter.framework.run.summary import RunSummary
from jupiter.framework.testing.sample_context import sample_ctx


def test_it_says_what_people_have_to_know() -> None:
    """Of a run that went wrong."""
    run = Run.new_run(sample_ctx(), "Review", 2.0).fail(sample_ctx(), "No such book")

    assert RunSummary.of(run) == RunSummary(
        status=RunStatus.FAILED,
        problem="No such book",
        cost_usd=0.0,
        cost_limit_usd=2.0,
    )
