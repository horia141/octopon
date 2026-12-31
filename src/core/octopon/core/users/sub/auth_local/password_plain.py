"""A password in plain text, as received from a user."""

from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.realm import (
    EventStoreRealm,
    RealmDecoder,
    RealmEncoder,
    RealmThing,
    WebRealm,
    only_in_realm,
)
from jupiter.framework.value import SecretValue, secret_value


@secret_value
@only_in_realm(WebRealm, EventStoreRealm)
class PasswordPlain(SecretValue):
    """A password in plain text, as received from a user."""

    password_raw: str


class PasswordPlainWebDecoder(RealmDecoder[PasswordPlain, WebRealm]):
    """Decode a password that somebody gives us."""

    def decode(self, value: RealmThing) -> PasswordPlain:
        """Decode a password that somebody gives us."""
        if not isinstance(value, str):
            raise InputValidationError(
                f"Expected password to be a string, got {value.__class__.__name__}"
            )

        return PasswordPlain(value)


class PasswordPlainEventStoreRealmEncoder(RealmEncoder[PasswordPlain, EventStoreRealm]):
    """Encode a password for storage in the Event Store."""

    def encode(self, value: PasswordPlain) -> RealmThing:
        """Encode a password for storage in the Event Store."""
        return "***********"
