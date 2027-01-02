"""Tests for what became of something that a run was told."""

from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.run.message.command_changed import RunCommandChanged
from jupiter.framework.testing.sample_run_world import there_and_back


def test_it_says_which_one() -> None:
    """Also after it was carried."""
    changed = RunCommandChanged(number=3, status=RunCommandStatus.DROPPED)

    assert there_and_back(changed) == changed
