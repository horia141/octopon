"""Tests for what keeps files."""

from jupiter.framework.object_store.object_store import ObjectNotFoundError


def test_a_file_that_is_not_there_says_which() -> None:
    """Who reads the logs wants to know."""
    assert "notes.txt" in str(ObjectNotFoundError("There is no file notes.txt"))
