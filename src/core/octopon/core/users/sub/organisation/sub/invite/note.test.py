"""Tests for the note of an invite."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.testing.codecs import read, stored_and_read_back
from octopon.core.users.sub.organisation.sub.invite.note import InviteNote


def test_a_note_is_stored_and_read_back() -> None:
    """On all of its lines."""
    note = InviteNote("Hi Bob,\njoin us!")

    assert str(note) == "Hi Bob,\njoin us!"
    assert stored_and_read_back(note) == note


@pytest.mark.parametrize("raw", ["", "  \n ", "a" * 501])
def test_a_note_says_something_and_not_too_much(raw: str) -> None:
    """Or there is none."""
    with pytest.raises(InputValidationError):
        read(InviteNote, raw)
