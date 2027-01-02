"""Tests for what a change did to a file."""

from octopon.core.apps.sub.source.file_change import SourceFileChange


def test_the_values_are_what_the_sites_go_by() -> None:
    """Each has words of its own there."""
    assert [str(it.value) for it in SourceFileChange] == [
        *("added", "changed", "moved", "removed")
    ]
