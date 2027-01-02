"""Tests for the word that events are saved."""

from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.events_saved import RunEventsSaved
from jupiter.framework.testing.sample_run_world import there_and_back


def test_it_says_up_to_which_one() -> None:
    """Also after it was carried."""
    assert there_and_back(RunEventsSaved(RunEventId(1, 9))).through == RunEventId(1, 9)
