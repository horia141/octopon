"""Tests for something that a member says in a quick edit."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.builder.sub.quick_edit.text import (
    QuickEditText,
    QuickEditTextDatabaseDecoder,
    QuickEditTextDatabaseEncoder,
)


def test_it_can_be_saved() -> None:
    """Without the room around it."""
    text = QuickEditTextDatabaseDecoder().decode(" Make it\n blue\n")

    assert text == QuickEditText("Make it\n blue")
    assert QuickEditTextDatabaseEncoder().encode(text) == str(text) == "Make it\n blue"


@pytest.mark.parametrize(
    ("text", "wrong"),
    [
        ("", "say something"),
        (" \n", "say something"),
        ("a" * 10_001, "at most 10000 characters"),
        ("a\0", "control characters"),
    ],
)
def test_some_texts_are_refused(text: str, wrong: str) -> None:
    """It says why."""
    with pytest.raises(InputValidationError, match=wrong):
        QuickEditText(text)


@pytest.mark.parametrize(
    ("text", "title"),
    [
        ("Make it blue", "Make it blue"),
        (" Make  it blue\nand red", "Make it blue"),
        ("word " * 16 + "x", "word " * 15 + "word…"),
        ("a" * 81, "a" * 80 + "…"),
    ],
)
def test_it_has_a_title(text: str, title: str) -> None:
    """Which is short, and ends between two words if it can."""
    assert QuickEditText(text).title == title
