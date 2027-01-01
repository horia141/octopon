"""Tests for what the services that push have in common."""

import logging

import httpx
import pytest
from jupiter.framework.testing.fixed_time_provider import FixedTimeProvider
from octopon.core.notifications.impl.push_service import PushService
from octopon.core.notifications.notification import Notification
from octopon.core.notifications.push_answer import PushAnswer
from octopon.core.notifications.testing.builders import a_notification


class _Pigeons(PushService):
    """A service that says how long a notification is good for, and nothing else."""

    async def send(self, target: str, notification: Notification) -> PushAnswer:
        """Send one."""
        response = await self._post(
            f"https://push.test/{target}",
            headers={"ttl": str(self._seconds_left(notification))},
            content=b"{}",
        )
        return PushAnswer.SENT if response.is_success else PushAnswer.TRY_AGAIN


async def test_it_is_posted_without_a_trace(caplog: pytest.LogCaptureFixture) -> None:
    """No library we call it with writes down where to."""
    asked: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        asked.append(request)
        return httpx.Response(400)

    with caplog.at_level(logging.DEBUG):
        pigeons = _Pigeons(FixedTimeProvider(), httpx.MockTransport(answer))
        assert await pigeons.send("a-secret", a_notification()) == PushAnswer.TRY_AGAIN

    (request,) = asked
    assert (request.method, str(request.url)) == ("POST", "https://push.test/a-secret")
    assert (request.headers["ttl"], request.content) == ("3600", b"{}")
    assert "a-secret" not in caplog.text


async def test_one_that_is_over_has_no_time_left() -> None:
    """And not less than none, which a service would refuse."""
    asked: list[str] = []

    def answer(request: httpx.Request) -> httpx.Response:
        asked.append(request.headers["ttl"])
        return httpx.Response(200)

    time = FixedTimeProvider()
    time.advance(minutes=61)
    pigeons = _Pigeons(time, httpx.MockTransport(answer))
    assert await pigeons.send("a-secret", a_notification()) == PushAnswer.SENT
    assert asked == ["0"]
