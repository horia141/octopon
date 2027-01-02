"""Tests for a file with some of what happened in a run."""

from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.segment import RunSegment


def test_it_says_where_the_file_is() -> None:
    """And what is in there."""
    segment = RunSegment(RunEventId(1, 1), RunEventId(1, 9), "runs/1/events/1.jsonl")

    assert segment.first < segment.last
    assert segment.object_key == "runs/1/events/1.jsonl"
