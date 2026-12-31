"""Tests for what Google calls somebody."""

from octopon.core.testing.codecs import stored, stored_and_read_back
from octopon.core.users.sub.auth_google.subject_id import GoogleSubjectId


def test_is_stored_as_google_says_it() -> None:
    """It looks like a number, but is too long for one."""
    subject_id = GoogleSubjectId("110169484474386276334")

    assert stored(subject_id) == "110169484474386276334" == str(subject_id)
    assert stored_and_read_back(subject_id) == subject_id
