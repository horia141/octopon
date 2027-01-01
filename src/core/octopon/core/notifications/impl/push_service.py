"""A service that brings notifications to the devices of one channel."""

from abc import ABC, abstractmethod
from typing import Final

import httpx
from jupiter.framework.time_provider import TimeProvider
from octopon.core.notifications.notification import Notification
from octopon.core.notifications.push_answer import PushAnswer

_TIMEOUT: Final[httpx.Timeout] = httpx.Timeout(10.0)


class PushService(ABC):
    """Sends notifications to the devices of one channel, through whoever runs it."""

    _time_provider: Final[TimeProvider]
    _transport: Final[httpx.AsyncBaseTransport | None]

    def __init__(
        self,
        time_provider: TimeProvider,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        """Constructor."""
        self._time_provider = time_provider
        self._transport = transport

    @abstractmethod
    async def send(self, target: str, notification: Notification) -> PushAnswer:
        """Send one to the target of a push address, and say what came of it."""

    def _now(self) -> int:
        return int(self._time_provider.get_current_time().the_ts.timestamp())

    def _seconds_left(self, notification: Notification) -> int:
        """How long a device that is off may still get it after."""
        return max(
            int(notification.expires_at.the_ts.timestamp()) - self._now(),
            0,
        )

    async def _post(
        self, url: str, *, headers: dict[str, str], content: bytes, http2: bool = False
    ) -> httpx.Response:
        """Post a push, and leave no trace of where to.

        It goes straight on the transport, as a client logs every address that it calls,
        and here the address is a secret. Nor is it to be logged from what this raises,
        a `httpx.HTTPError`, which often has it.
        """
        async with (
            self._transport
            or httpx.AsyncHTTPTransport(http1=not http2, http2=http2) as transport
        ):
            response = await transport.handle_async_request(
                httpx.Request(
                    "POST",
                    url,
                    headers=headers,
                    content=content,
                    extensions={"timeout": _TIMEOUT.as_dict()},
                )
            )
            await response.aread()
            return response
