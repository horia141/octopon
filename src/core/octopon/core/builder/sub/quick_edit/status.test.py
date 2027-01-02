"""Tests for how far a quick edit is."""

from octopon.core.builder.sub.quick_edit.status import QuickEditStatus


def test_the_sites_know_them_by_these() -> None:
    """Each has words of its own there."""
    assert [it.value for it in QuickEditStatus] == [
        *("waiting", "working", "asking", "ready", "stopped", "at-limit", "failed"),
        *("accepted", "discarded"),
    ]
