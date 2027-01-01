"""What we can ask Google or Apple about somebody with, later on."""

from cryptography.fernet import Fernet
from jupiter.framework.realm.realm import (
    DatabaseRealm,
    EventStoreRealm,
    RealmDecoder,
    RealmDecodingError,
    RealmEncoder,
    RealmThing,
    only_in_realm,
)
from jupiter.framework.value import SecretValue, secret_value


@secret_value
@only_in_realm(DatabaseRealm, EventStoreRealm)
class OauthRefreshTokenEncrypted(SecretValue):
    """What we can ask Google or Apple about somebody with, later on.

    It is encrypted, so that the database alone is of no use to anybody.
    """

    token_encrypted: str

    @staticmethod
    def from_plain(plain: str, key: str) -> "OauthRefreshTokenEncrypted":
        """Encrypt what they gave us."""
        return OauthRefreshTokenEncrypted(Fernet(key).encrypt(plain.encode()).decode())

    def to_plain(self, key: str) -> str:
        """What they gave us, to send it to them."""
        return Fernet(key).decrypt(self.token_encrypted.encode()).decode()


class OauthRefreshTokenEncryptedDatabaseEncoder(
    RealmEncoder[OauthRefreshTokenEncrypted, DatabaseRealm]
):
    """Encode to a database primitive."""

    def encode(self, value: OauthRefreshTokenEncrypted) -> RealmThing:
        """Encode to a database primitive."""
        return value.token_encrypted


class OauthRefreshTokenEncryptedDatabaseDecoder(
    RealmDecoder[OauthRefreshTokenEncrypted, DatabaseRealm]
):
    """Decode from a database primitive."""

    def decode(self, value: RealmThing) -> OauthRefreshTokenEncrypted:
        """Decode from a database primitive."""
        if not isinstance(value, str):
            raise RealmDecodingError(
                f"Expected an encrypted token to be a string, got {value.__class__.__name__}"
            )
        return OauthRefreshTokenEncrypted(value)


class OauthRefreshTokenEncryptedEventStoreRealmEncoder(
    RealmEncoder[OauthRefreshTokenEncrypted, EventStoreRealm]
):
    """Encode for the Event Store, without leaking it."""

    def encode(self, value: OauthRefreshTokenEncrypted) -> RealmThing:
        """Encode for the Event Store."""
        return "*" * 32
