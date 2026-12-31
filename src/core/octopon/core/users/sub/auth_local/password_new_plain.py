"""A new password in plain text, as received from a user."""

import re
from re import Pattern
from typing import Final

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

_PASSWORD_PLAIN_RE: Final[Pattern[str]] = re.compile(r"^\S+$")
_PASSWORD_MIN_LENGTH: Final[int] = 10


@secret_value
@only_in_realm(WebRealm, EventStoreRealm)
class PasswordNewPlain(SecretValue):
    """A new password in plain text, as received from a user."""

    password_raw: str

    @staticmethod
    def from_raw(password_raw: str) -> "PasswordNewPlain":
        """Check a password that somebody chose."""
        if not _PASSWORD_PLAIN_RE.match(password_raw):
            raise InputValidationError(
                "Expected password to have no spaces, and not to be empty"
            )

        if len(password_raw) < _PASSWORD_MIN_LENGTH:
            raise InputValidationError(
                f"Expected password to be at least {_PASSWORD_MIN_LENGTH} characters long"
            )
        return PasswordNewPlain(password_raw)


class PasswordNewPlainWebDecoder(RealmDecoder[PasswordNewPlain, WebRealm]):
    """Decode a new password that somebody gives us."""

    def decode(self, value: RealmThing) -> PasswordNewPlain:
        """Decode a new password that somebody gives us."""
        if not isinstance(value, str):
            raise InputValidationError(
                f"Expected password to be a string, got {value.__class__.__name__}"
            )

        return PasswordNewPlain.from_raw(value)


class PasswordNewPlainEventStoreRealmEncoder(
    RealmEncoder[PasswordNewPlain, EventStoreRealm]
):
    """Encode a new password for storage in the Event Store."""

    def encode(self, value: PasswordNewPlain) -> RealmThing:
        """Encode a new password for storage in the Event Store."""
        return "***********"
