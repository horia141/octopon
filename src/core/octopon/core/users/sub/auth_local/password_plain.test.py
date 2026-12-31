"""Tests for a password as a user types it to sign in."""

import pytest
from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.realm import EventStoreRealm, WebRealm
from octopon.core.testing.codecs import decoded_in, encoded_in
from octopon.core.users.sub.auth_local.password_plain import PasswordPlain


def test_any_password_comes_in_as_typed() -> None:
    """An old one may not meet today's rules, so none are checked."""
    assert decoded_in(PasswordPlain, "short", WebRealm) == PasswordPlain("short")


def test_what_is_not_text_is_not_a_password() -> None:
    """From the web."""
    with pytest.raises(InputValidationError):
        decoded_in(PasswordPlain, 12, WebRealm)


def test_a_password_is_never_written_to_the_event_store() -> None:
    """Only stars are."""
    assert "secret" not in str(encoded_in(PasswordPlain("secret"), EventStoreRealm))
