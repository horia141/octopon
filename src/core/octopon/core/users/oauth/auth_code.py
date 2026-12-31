"""What Google or Apple sends somebody back with, once they said yes."""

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
class OauthCode(SecretValue):
    """What Google or Apple sends somebody back with, once they said yes.

    We exchange it for who they are. It works once and not for long, and is never stored.
    """

    code_raw: str


class OauthCodeWebDecoder(RealmDecoder[OauthCode, WebRealm]):
    """Decode a code that somebody gives us."""

    def decode(self, value: RealmThing) -> OauthCode:
        """Decode a code that somebody gives us."""
        if not isinstance(value, str) or value == "":
            raise InputValidationError("Expected a code")
        return OauthCode(value)


class OauthCodeEventStoreRealmEncoder(RealmEncoder[OauthCode, EventStoreRealm]):
    """Encode a code for the Event Store, without leaking it."""

    def encode(self, value: OauthCode) -> RealmThing:
        """Encode for the Event Store."""
        return "*" * 32
