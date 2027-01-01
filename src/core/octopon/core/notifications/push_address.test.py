"""Tests for where a device gets its pushes."""

import pytest
from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.realm import (
    DatabaseRealm,
    EventStoreRealm,
    RealmDecodingError,
    WebRealm,
)
from octopon.core.notifications.push_address import PushAddress
from octopon.core.notifications.push_channel import PushChannel
from octopon.core.notifications.testing.builders import a_subscription, an_address
from octopon.core.testing.world import realm_codec_registry

_REALMS = realm_codec_registry()
_MASK = "*" * 16


def test_an_address_names_its_channel() -> None:
    """And has what the browser gave, the same however it was written."""
    address = PushAddress.from_client(f"web-push {a_subscription()}")

    assert address.channel == PushChannel.WEB_PUSH
    assert address == PushAddress.from_client(
        f"web-push {a_subscription(somethingNew=True)}"
    )


def test_an_address_of_an_app_is_its_token() -> None:
    """Written the same way each time, as far as its channel lets us."""
    apple = PushAddress.from_client(f"apple {'0A' * 32}")
    assert (apple.channel, apple.target) == (PushChannel.APPLE, "0a" * 32)

    firebase = PushAddress.from_client(f"firebase {'aB' * 20}")
    assert (firebase.channel, firebase.target) == (PushChannel.FIREBASE, "aB" * 20)


@pytest.mark.parametrize(
    "raw",
    [
        "",
        "web-push",
        "web-push {}",
        "apple",
        "apple 0a/..",
        "firebase a b",
        "pigeon {}",
    ],
)
def test_what_is_no_address_is_refused(raw: str) -> None:
    """Of a channel that we have, and as a browser or an app gives it."""
    with pytest.raises(InputValidationError):
        PushAddress.from_client(raw)


def test_it_is_stored_as_it_is_and_masked_everywhere_else() -> None:
    """Neither the mutation records nor a client get to see it."""
    address = an_address()

    stored = _REALMS.get_encoder(PushAddress, DatabaseRealm).encode(address)
    assert stored == address.to_raw()
    assert _REALMS.get_decoder(PushAddress, DatabaseRealm).decode(stored) == address
    assert _REALMS.get_encoder(PushAddress, WebRealm).encode(address) == _MASK
    assert _REALMS.get_encoder(PushAddress, EventStoreRealm).encode(address) == _MASK


def test_a_client_gives_one_as_a_string() -> None:
    """Checked, unlike what is read from storage, which already was."""
    decoder = _REALMS.get_decoder(PushAddress, WebRealm)

    assert decoder.decode(an_address().to_raw()) == an_address()
    with pytest.raises(InputValidationError):
        decoder.decode("web-push {}")
    with pytest.raises(RealmDecodingError):
        decoder.decode(7)
    with pytest.raises(RealmDecodingError):
        _REALMS.get_decoder(PushAddress, DatabaseRealm).decode(7)


def test_it_is_not_shown() -> None:
    """In a log or an error, say."""
    assert "fcm" not in str(an_address())
    assert "fcm" not in repr(an_address())
