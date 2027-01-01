"""Tests for what is in a folder of the source of an app."""

from octopon.core.apps.sub.source.entry import SourceEntry
from octopon.core.apps.sub.source.path import SourcePath


def test_folders_are_before_files_and_capitals_make_no_difference() -> None:
    """As in most programs that show a folder."""
    entries = [
        SourceEntry(path=SourcePath(f"top/{name}"), is_folder=is_folder, size=None)
        for name, is_folder in (
            *(("README.md", False), ("a.txt", False), ("A.txt", False)),
            *(("zoo", True), ("Lib", True)),
        )
    ]

    ordered = sorted(entries, key=lambda it: it.sort_key)

    assert [it.path.name for it in ordered] == [
        *("Lib", "zoo"),
        *("A.txt", "a.txt", "README.md"),
    ]
