"""Tests for what Google or Apple sends somebody back with."""

import pytest
from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.realm import EventStoreRealm, WebRealm
from octopon.core.testing.codecs import decoded_in, encoded_in
from octopon.core.users.oauth.auth_code import OauthCode


def test_is_taken_as_it_is_and_never_recorded() -> None:
    """Whoever has it could sign in with it."""
    code = decoded_in(OauthCode, "4/abc", WebRealm)

    assert code.code_raw == "4/abc"
    assert "4/abc" not in str(encoded_in(code, EventStoreRealm))


@pytest.mark.parametrize("raw", ["", None, 7])
def test_has_to_be_there(raw: str | int | None) -> None:
    """And be text."""
    with pytest.raises(InputValidationError, match="Expected a code"):
        decoded_in(OauthCode, raw, WebRealm)
