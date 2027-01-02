"""Tests for how far a run is."""

from jupiter.framework.run.status import RunStatus


def test_each_has_a_name_of_its_own() -> None:
    """They are saved by it."""
    assert RunStatus.get_all_values() == [
        "queued",
        "working",
        "asking",
        "idle",
        "stopped",
        "at-limit",
        "failed",
        "ended",
    ]
