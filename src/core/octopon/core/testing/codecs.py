"""What a value is for its codecs, for the tests of values.

A value is stored as its codec for the database writes it, and comes back as its codec reads it.
These find the codecs the way the server does, so a test also checks that the value has them.
"""

from typing import TypeVar

from jupiter.framework.realm.realm import DomainThing, Realm, RealmThing
from octopon.core.testing.world import realm_codec_registry

_T = TypeVar("_T", bound=DomainThing)


def stored(value: DomainThing) -> RealmThing:
    """What the database gets for a value."""
    return realm_codec_registry().db_encode(value)


def read(value_type: type[_T], raw: RealmThing) -> _T:
    """A value, read from what the database has."""
    return realm_codec_registry().db_decode(value_type, raw)


def stored_and_read_back(value: _T) -> _T:
    """A value, stored and read again."""
    return read(type(value), stored(value))


def encoded_in(value: DomainThing, realm: type[Realm]) -> RealmThing:
    """What a realm other than the database gets for a value, the web say."""
    return realm_codec_registry().get_encoder(type(value), realm).encode(value)


def decoded_in(value_type: type[_T], raw: RealmThing, realm: type[Realm]) -> _T:
    """A value, read from what a realm other than the database sent."""
    return realm_codec_registry().get_decoder(value_type, realm).decode(raw)
