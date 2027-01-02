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
from octopon.core.notifications.testing.keys import (
    AN_APPLE_KEY,
    a_firebase_account,
    pem_of,
)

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


_NONE = {
    "web_push_private_key": "FAKEFAKE",
    "apple_team_id": "FAKEFAKE",
    "apple_push_key_id": "FAKEFAKE",
    "apple_push_private_key": "FAKEFAKE",
    "firebase_service_account": "FAKEFAKE",
}
_APPLE = {
    "apple_team_id": "TEAM",
    "apple_push_key_id": "KEY",
    "apple_push_private_key": pem_of(AN_APPLE_KEY),
}


def _with_keys(**keys: str) -> PushNotificationSender:
    return PushNotificationSender.with_keys(
        FixedTimeProvider(),
        web_push_contact_url="https://example.com",
        apple_app_id="com.example.mobile",
        is_apple_sandbox=True,
        **{**_NONE, **keys},
    )


@pytest.mark.parametrize(
    ("keys", "channel"),
    [
        (
            {"web_push_private_key": f" {_KEY.private_key_base64url} "},
            PushChannel.WEB_PUSH,
        ),
        (_APPLE, PushChannel.APPLE),
        (
            {"firebase_service_account": json.dumps(a_firebase_account())},
            PushChannel.FIREBASE,
        ),
    ],
)
def test_it_has_the_channels_that_there_are_keys_of(
    keys: dict[str, str], channel: PushChannel
) -> None:
    """Such as only that of Android."""
    assert _with_keys(**keys).channels == [channel]


@pytest.mark.parametrize("fake", [" ", "FAKEFAKE"])
def test_it_needs_a_real_key(fake: str) -> None:
    """Browsers are reached with it from then on, so it is not one that is in git."""
    with pytest.raises(Exception, match="A real WEB_PUSH_PRIVATE_KEY, "):
        _with_keys(web_push_private_key=fake)


def test_the_team_of_apple_alone_is_no_key() -> None:
    """It is there for signing in, too."""
    with pytest.raises(Exception, match="A real WEB_PUSH_PRIVATE_KEY, "):
        _with_keys(apple_team_id="TEAM")


@pytest.mark.parametrize("missing", list(_APPLE))
def test_half_of_what_apple_wants_is_a_mistake(missing: str) -> None:
    """Rather than a channel that is quietly not there, even next to another."""
    with pytest.raises(Exception, match="go together"):
        _with_keys(
            web_push_private_key=_KEY.private_key_base64url,
            **{**_APPLE, missing: "FAKEFAKE"},
        )
