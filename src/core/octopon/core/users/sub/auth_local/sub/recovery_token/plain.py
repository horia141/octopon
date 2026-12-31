"""A recovery token for auth systems."""

import uuid

from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.realm import (
    DatabaseRealm,
    EventStoreRealm,
    RealmDecoder,
    RealmEncoder,
    RealmThing,
)
from jupiter.framework.value import SecretValue, secret_value


@secret_value
class RecoveryTokenPlain(SecretValue):
    """A recovery token for auth systems."""

    token: str

    @staticmethod
    def new_recovery_token() -> "RecoveryTokenPlain":
        """Construct a new recovery token."""
        token = str(uuid.uuid4())
        return RecoveryTokenPlain(token)


class RecoveryTokenPlainDatabaseEncoder(
    RealmEncoder[RecoveryTokenPlain, DatabaseRealm]
):
    """Encode a recovery token, for the person who is shown it."""

    def encode(self, value: RecoveryTokenPlain) -> RealmThing:
        """Encode a recovery token, for the person who is shown it."""
        return value.token


class RecoveryTokenPlainDatabaseDecoder(
    RealmDecoder[RecoveryTokenPlain, DatabaseRealm]
):
    """Decode a recovery token that somebody gives us."""

    def decode(self, value: RealmThing) -> RecoveryTokenPlain:
        """Decode a recovery token that somebody gives us."""
        if not isinstance(value, str):
            raise InputValidationError(
                f"Expected recovery token to be a string, got {value.__class__.__name__}"
            )

        try:
            uuid.UUID(value, version=4)
        except (ValueError, TypeError) as err:
            raise InputValidationError("Recovery token has a bad format") from err
        return RecoveryTokenPlain(value)


class RecoveryTokenPlainEventStoreRealmEncoder(
    RealmEncoder[RecoveryTokenPlain, EventStoreRealm]
):
    """Encode a recovery token plain for the Event Store, without leaking it."""

    def encode(self, value: RecoveryTokenPlain) -> RealmThing:
        """Encode for the Event Store."""
        return "*" * 32
