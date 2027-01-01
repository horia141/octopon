"""Tests for a notification, as it is sent to a device."""

from jupiter.framework.realm.realm import DatabaseRealm
from octopon.core.notifications.notification import Notification
from octopon.core.notifications.testing.builders import a_notification
from octopon.core.testing.world import realm_codec_registry


def test_it_can_wait_to_be_sent() -> None:
    """So it can be written down, and is the same when it is read."""
    realms = realm_codec_registry()
    written = realms.get_encoder(Notification, DatabaseRealm).encode(a_notification())

    read = realms.get_decoder(Notification, DatabaseRealm).decode(written)

    assert read == a_notification()
