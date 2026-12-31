"""Tests for a new password a user chooses."""

import pytest
from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.realm import EventStoreRealm, WebRealm
from octopon.core.testing.codecs import decoded_in, encoded_in
from octopon.core.users.sub.auth_local.password_new_plain import PasswordNewPlain


@pytest.mark.parametrize("raw", ["0123456789", "correct-horse-battery-staple"])
def test_a_new_password_is_ten_characters_or_more(raw: str) -> None:
    """Without spaces."""
    assert PasswordNewPlain.from_raw(raw).password_raw == raw


@pytest.mark.parametrize(
    "raw", ["", "012345678", "with spaces in it", "tab\there-is-long"]
)
def test_a_short_password_or_one_with_spaces_is_refused(raw: str) -> None:
    """Under ten characters, or with any white space."""
    with pytest.raises(InputValidationError):
        PasswordNewPlain.from_raw(raw)


def test_a_new_password_is_checked_as_it_comes_in() -> None:
    """From the web."""
    assert decoded_in(PasswordNewPlain, "0123456789", WebRealm) == PasswordNewPlain(
        "0123456789"
    )
    with pytest.raises(InputValidationError):
        decoded_in(PasswordNewPlain, "short", WebRealm)
    with pytest.raises(InputValidationError):
        decoded_in(PasswordNewPlain, 12, WebRealm)


def test_a_new_password_is_never_written_to_the_event_store() -> None:
    """Only stars are."""
    encoded = encoded_in(PasswordNewPlain("0123456789"), EventStoreRealm)

    assert "0123456789" not in str(encoded)
