"""Tests for a file in the source of an app."""

import pytest
from octopon.core.apps.sub.source.content import SourceContent
from octopon.core.apps.sub.source.file import SourceFile
from octopon.core.apps.sub.source.path import SourcePath

_PATH = SourcePath("a/file")


@pytest.mark.parametrize("text", ["", "Hello\n", "Grüße, 世界 🚀"])
def test_text_is_there_to_read(text: str) -> None:
    """The size is that of the file, and not how many letters there are."""
    file = SourceFile.from_bytes(_PATH, text.encode())

    assert (file.content, file.text) == (SourceContent.TEXT, text)
    assert file.size == len(text.encode())


@pytest.mark.parametrize("raw", [b"\x89PNG\r\n", b"a\0b", "Grüße".encode("latin-1")])
def test_what_is_no_text_is_not_shown_as_such(raw: bytes) -> None:
    """Neither is text that is not in UTF-8."""
    file = SourceFile.from_bytes(_PATH, raw)

    assert (file.content, file.text) == (SourceContent.NOT_TEXT, "")
    assert file.size == len(raw)


def test_what_is_too_long_only_says_how_long_it_is() -> None:
    """So it does not have to be read."""
    file = SourceFile.too_long(_PATH, 10**9)

    assert (file.content, file.text) == (SourceContent.TOO_LONG, "")
    assert file.size == 10**9
