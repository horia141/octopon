"""Tests for what became of a command."""

from jupiter.framework.run.command_status import RunCommandStatus


def test_a_new_worker_is_told_what_no_worker_got_done() -> None:
    """That is also what an earlier one only took."""
    assert [status for status in RunCommandStatus if status.is_open] == [
        RunCommandStatus.WAITING,
        RunCommandStatus.TAKEN,
    ]
