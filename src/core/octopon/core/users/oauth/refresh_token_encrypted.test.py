"""Tests for what we can ask Google or Apple about somebody with."""

import pytest
from cryptography.fernet import Fernet, InvalidToken
from jupiter.framework.realm.realm import EventStoreRealm, RealmDecodingError
from octopon.core.testing.codecs import encoded_in, read, stored, stored_and_read_back
from octopon.core.users.oauth.refresh_token_encrypted import OauthRefreshTokenEncrypted

_KEY = Fernet.generate_key().decode()


def test_is_only_readable_with_the_key() -> None:
    """In the database it says nothing, and in the log not even that."""
    token = OauthRefreshTokenEncrypted.from_plain("1//refresh", _KEY)

    assert "1//refresh" not in str(stored(token))
    assert token.token_encrypted not in str(encoded_in(token, EventStoreRealm))
    assert stored_and_read_back(token).to_plain(_KEY) == "1//refresh"
    with pytest.raises(InvalidToken):
        token.to_plain(Fernet.generate_key().decode())


def test_is_text() -> None:
    """Anything else in the database is an error."""
    with pytest.raises(RealmDecodingError, match="got int"):
        read(OauthRefreshTokenEncrypted, 7)
