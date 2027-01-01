"""Tests for the sender that picks the channel."""

import json
from collections.abc import Callable

import httpx
import pytest
from jupiter.framework.testing.fixed_time_provider import FixedTimeProvider
from octopon.core.notifications.impl.apple_push import ApplePush
from octopon.core.notifications.impl.apple_push_key import ApplePushKey
from octopon.core.notifications.impl.firebase_account import FirebaseAccount
from octopon.core.notifications.impl.firebase_push import FirebasePush
from octopon.core.notifications.impl.push_notification_sender import (
    PushNotificationSender,
)
from octopon.core.notifications.impl.web_push import WebPush
from octopon.core.notifications.impl.web_push_key import WebPushKey
from octopon.core.notifications.push_address import PushAddress
from octopon.core.notifications.push_answer import PushAnswer
from octopon.core.notifications.push_channel import PushChannel
from octopon.core.notifications.testing.builders import a_notification, an_address
from octopon.core.notifications.testing.keys import AN_APPLE_KEY, a_firebase_account

_KEY = WebPushKey.generate()
_AN_IPHONE = PushAddress(PushChannel.APPLE, "0a" * 32)
_AN_ANDROID = PushAddress(PushChannel.FIREBASE, "a" * 40)


def _web_push(answer: Callable[[httpx.Request], httpx.Response]) -> WebPush:
    return WebPush(
        _KEY, "https://example.com", FixedTimeProvider(), httpx.MockTransport(answer)
    )


async def test_each_address_is_sent_to_through_its_channel() -> None:
    """And a browser subscribes with the key of its own."""
    asked: list[str] = []

    def answer(request: httpx.Request) -> httpx.Response:
        asked.append(request.url.host + request.url.path.split("/", 2)[1])
        return httpx.Response(
            200,
            json={"access_token": "a", "expires_in": 3600},  # nosec B105
        )

    time = FixedTimeProvider()
    transport = httpx.MockTransport(answer)
    sender = PushNotificationSender(
        _web_push(answer),
        ApplePush(
            ApplePushKey("TEAM", "KEY", AN_APPLE_KEY),
            "com.example.mobile",
            time,
            transport=transport,
        ),
        FirebasePush(
            FirebaseAccount.from_json(json.dumps(a_firebase_account())),
            time,
            transport=transport,
        ),
    )

    assert sender.channels == list(PushChannel)
    assert sender.web_push_public_key == _KEY.public_key_base64url
    for address in (an_address(), _AN_IPHONE, _AN_ANDROID):
        assert await sender.send(address, a_notification()) == PushAnswer.SENT
    assert asked == [
        "fcm.googleapis.comfcm",
        "api.push.apple.com3",
        "oauth2.googleapis.comtoken",
        "fcm.googleapis.comv1",
    ]


@pytest.mark.parametrize("address", [an_address(), _AN_IPHONE, _AN_ANDROID])
async def test_a_channel_with_no_keys_is_not_offered(
    address: PushAddress, caplog: pytest.LogCaptureFixture
) -> None:
    """A device from when it had some is kept for when they are back."""
    sender = PushNotificationSender(None, None, None)

    assert sender.channels == []
    assert sender.web_push_public_key is None
    assert await sender.send(address, a_notification()) == PushAnswer.TRY_AGAIN
    assert f"no keys to send to {address.channel.value}" in caplog.text
    assert address.target not in caplog.text
