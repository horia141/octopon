"""Tests for what a change did to a file."""

from jupiter.framework.realm.realm import WebRealm
from octopon.core.apps.sub.source.content import SourceContent
from octopon.core.apps.sub.source.file_change import SourceFileChange
from octopon.core.apps.sub.source.file_diff import SourceFileDiff
from octopon.core.apps.sub.source.path import SourcePath
from octopon.core.testing.codecs import encoded_in


def test_a_site_gets_what_it_did() -> None:
    """Where the file was before is only there if it was moved."""
    diff = SourceFileDiff(
        path=SourcePath("a.txt"),
        old_path=None,
        change=SourceFileChange.ADDED,
        content=SourceContent.TEXT,
        lines="@@ -0,0 +1 @@\n+a",
    )

    assert encoded_in(diff, WebRealm) == {
        "path": "a.txt",
        "old_path": None,
        "change": "added",
        "content": "text",
        "lines": "@@ -0,0 +1 @@\n+a",
    }
