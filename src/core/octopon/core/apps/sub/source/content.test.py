"""Tests for whether there is text to show."""

from octopon.core.apps.sub.source.content import SourceContent


def test_the_values_are_what_the_sites_go_by() -> None:
    """Each shows something else."""
    assert [str(it.value) for it in SourceContent] == ["text", "not-text", "too-long"]
