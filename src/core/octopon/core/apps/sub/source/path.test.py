"""Tests for where a file or folder is in the source of an app."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.sub.source.path import SourcePath
from octopon.core.testing.codecs import read, stored_and_read_back


@pytest.mark.parametrize(
    ("raw", "name"),
    [
        ("README.md", "README.md"),
        ("src/main.py", "main.py"),
        ("a b/ü/..c", "..c"),
        ("-rf", "-rf"),
        ("a" * 4096, "a" * 4096),
    ],
)
def test_it_can_have_anything_that_a_name_can(raw: str, name: str) -> None:
    """And it knows what the file is called."""
    path = SourcePath(raw)

    assert (str(path), path.name, path.is_top) == (raw, name, False)
    assert stored_and_read_back(path) == path


def test_the_top_folder_is_the_empty_path() -> None:
    """It has no name."""
    assert read(SourcePath, "") == SourcePath.top()
    assert SourcePath.top().is_top
    assert SourcePath.top().name == ""


@pytest.mark.parametrize(
    "raw",
    [
        "/etc",
        "src/",
        "a//b",
        ".",
        "..",
        "../a",
        "a/../../b",
        "a\0b",
        "\ud800",
        "a" * 4097,
    ],
)
def test_it_stays_in_the_source(raw: str) -> None:
    """And it is always written the same way."""
    with pytest.raises(InputValidationError):
        SourcePath(raw)
