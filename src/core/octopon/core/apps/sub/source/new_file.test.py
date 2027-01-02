"""Tests for a file to put in the source of an app."""

from octopon.core.apps.sub.source.new_file import NewSourceFile
from octopon.core.apps.sub.source.path import SourcePath


def test_a_file_is_no_program_unless_it_says_so() -> None:
    """Few are."""
    assert not NewSourceFile(SourcePath("README.md"), b"").is_executable
