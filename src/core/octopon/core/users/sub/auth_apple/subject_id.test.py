"""Tests for what Apple calls somebody."""

from octopon.core.testing.codecs import stored, stored_and_read_back
from octopon.core.users.sub.auth_apple.subject_id import AppleSubjectId


def test_is_stored_as_apple_says_it() -> None:
    """Which has dots in it."""
    subject_id = AppleSubjectId("001234.abcdef0123456789.1234")

    assert stored(subject_id) == "001234.abcdef0123456789.1234" == str(subject_id)
    assert stored_and_read_back(subject_id) == subject_id
