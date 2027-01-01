"""Tests for the ways to sign in."""

import pytest
from octopon.core.testing.codecs import read, stored
from octopon.core.users.auth_method import UserAuthMethod


@pytest.mark.parametrize(
    ("method", "raw"),
    [
        (UserAuthMethod.LOCAL, "local"),
        (UserAuthMethod.GOOGLE, "google"),
        (UserAuthMethod.APPLE, "apple"),
    ],
)
def test_is_stored_by_its_name(method: UserAuthMethod, raw: str) -> None:
    """Which the database has, so it stays."""
    assert stored(method) == raw
    assert read(UserAuthMethod, raw) == method
