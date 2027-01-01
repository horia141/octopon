"""Tests for sending a notification to an app on a device of Apple."""

import json
import logging
from collections.abc import Callable
from typing import Final

import httpx
import jwt
import pytest
from jupiter.framework.testing.fixed_time_provider import FixedTimeProvider
from octopon.core.notifications.impl.apple_push import ApplePush
from octopon.core.notifications.impl.apple_push_key import ApplePushKey
from octopon.core.notifications.push_answer import PushAnswer
from octopon.core.notifications.testing.builders import a_notification
from octopon.core.notifications.testing.keys import AN_APPLE_KEY

_TOKEN: Final[str] = "0a1b" * 16
_KEY: Final[ApplePushKey] = ApplePushKey("TEAM", "KEY", AN_APPLE_KEY)


def _apple_push(
    answer: Callable[[httpx.Request], httpx.Response],
    time: FixedTimeProvider,
    *,
    is_sandbox: bool = False,
) -> ApplePush:
    return ApplePush(
        _KEY,
        "com.example.mobile",
        time,
        is_sandbox=is_sandbox,
        transport=httpx.MockTransport(answer),
    )


async def test_an_iphone_is_posted_to() -> None:
    """What it shows and opens, signed, and good for as long as the notification is."""
    asked: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        asked.append(request)
        return httpx.Response(200)

    notification = a_notification()
    apple_push = _apple_push(answer, FixedTimeProvider())
    assert await apple_push.send(_TOKEN, notification) == PushAnswer.SENT

    (request,) = asked
    assert str(request.url) == f"https://api.push.apple.com/3/device/{_TOKEN}"
    assert json.loads(request.content) == {
        "aps": {
            "alert": {"title": "It is done", "body": "Groceries has a list now"},
            "sound": "default",
            "thread-id": "/app",
        },
        "path": "/app",
    }
    assert request.headers["apns-topic"] == "com.example.mobile"
    assert request.headers["apns-push-type"] == "alert"
    assert request.headers["apns-expiration"] == str(
        int(notification.expires_at.the_ts.timestamp())
    )
    scheme, _, token = request.headers["authorization"].partition(" ")
    claims = jwt.decode(
        token,
        AN_APPLE_KEY.public_key(),
        algorithms=["ES256"],
        options={"verify_iat": False},
    )
    assert (scheme, claims["iss"]) == ("bearer", "TEAM")
    assert jwt.get_unverified_header(token)["kid"] == "KEY"


async def test_the_apps_from_xcode_are_elsewhere() -> None:
    """At the other of Apple's two servers."""
    hosts: list[str] = []

    def answer(request: httpx.Request) -> httpx.Response:
        hosts.append(request.url.host)
        return httpx.Response(200)

    await _apple_push(answer, FixedTimeProvider(), is_sandbox=True).send(
        _TOKEN, a_notification()
    )

    assert hosts == ["api.sandbox.push.apple.com"]


async def test_apple_is_not_given_a_new_signature_each_time() -> None:
    """It minds one within 20 minutes, and takes none older than an hour."""
    signed: list[tuple[str, int]] = []
    time = FixedTimeProvider()

    def answer(request: httpx.Request) -> httpx.Response:
        token = request.headers["authorization"].removeprefix("bearer ")
        claims = jwt.decode(token, options={"verify_signature": False})
        signed.append((token, claims["iat"]))
        return httpx.Response(200)

    apple_push = _apple_push(answer, time)
    for minutes in (0, 10, 20):
        time.advance(minutes=minutes)
        await apple_push.send(_TOKEN, a_notification())
    # As one does that starts anew.
    await _apple_push(answer, time).send(_TOKEN, a_notification())

    assert signed[0] == signed[1]
    assert signed[2][1] == signed[0][1] + 30 * 60 == signed[3][1]


@pytest.mark.parametrize(
    ("status", "reason", "answer", "logged"),
    [
        (410, "Unregistered", PushAnswer.DEVICE_GONE, None),
        (400, "BadDeviceToken", PushAnswer.DEVICE_GONE, None),
        (400, "DeviceTokenNotForTopic", PushAnswer.TRY_AGAIN, logging.ERROR),
        (403, "InvalidProviderToken", PushAnswer.TRY_AGAIN, logging.ERROR),
        (429, "TooManyRequests", PushAnswer.TRY_AGAIN, logging.WARNING),
        (503, "Shutdown", PushAnswer.TRY_AGAIN, logging.WARNING),
    ],
)
async def test_what_apple_answers_is_told(
    caplog: pytest.LogCaptureFixture,
    status: int,
    reason: str,
    answer: PushAnswer,
    logged: int | None,
) -> None:
    """And logged with its reason, without the token, when something is off."""
    apple_push = _apple_push(
        lambda _: httpx.Response(status, json={"reason": reason}), FixedTimeProvider()
    )

    with caplog.at_level(logging.DEBUG):
        assert await apple_push.send(_TOKEN, a_notification()) == answer

    records = [r for r in caplog.records if r.name.startswith("octopon")]
    assert [r.levelno for r in records] == ([] if logged is None else [logged])
    assert all(reason in r.getMessage() for r in records)
    assert _TOKEN not in caplog.text


async def test_an_answer_with_no_reason_is_told_too(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """From something on the way, say."""
    apple_push = _apple_push(
        lambda _: httpx.Response(502, text="Bad gateway"), FixedTimeProvider()
    )

    assert await apple_push.send(_TOKEN, a_notification()) == PushAnswer.TRY_AGAIN
    assert "no reason given" in caplog.text


async def test_when_apple_is_not_there_it_is_tried_again(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """And the token is not in what is logged either."""

    def fail(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectTimeout(f"No answer from {request.url}")

    answer = await _apple_push(fail, FixedTimeProvider()).send(_TOKEN, a_notification())

    assert answer == PushAnswer.TRY_AGAIN
    assert "Could not reach api.push.apple.com: ConnectTimeout" in caplog.text
    assert _TOKEN not in caplog.text
