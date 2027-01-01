"""Sends notifications to our apps on the devices of Apple, through its push service."""

import json
import logging
from typing import Final

import httpx
import jwt
from jupiter.framework.time_provider import TimeProvider
from octopon.core.notifications.impl.apple_push_key import ApplePushKey
from octopon.core.notifications.impl.push_service import PushService
from octopon.core.notifications.notification import Notification
from octopon.core.notifications.push_answer import PushAnswer

LOGGER = logging.getLogger(__name__)

_HOST: Final[str] = "api.push.apple.com"
# What the apps that are started from Xcode are known to.
_SANDBOX_HOST: Final[str] = "api.sandbox.push.apple.com"
# Apple takes what we sign for an hour, and minds a new one within 20 minutes. So it is
# signed for the same half hour, however often the server starts.
_SIGNED_EVERY_SECONDS: Final[int] = 30 * 60


class ApplePush(PushService):
    """Sends notifications to our apps on iPhones, iPads and the Mac, through Apple (APNs)."""

    _key: Final[ApplePushKey]
    _bundle_id: Final[str]
    _host: Final[str]
    _signed: tuple[int, str] | None

    def __init__(
        self,
        key: ApplePushKey,
        bundle_id: str,
        time_provider: TimeProvider,
        *,
        is_sandbox: bool = False,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        """Constructor."""
        super().__init__(time_provider, transport)
        self._key = key
        self._bundle_id = bundle_id
        self._host = _SANDBOX_HOST if is_sandbox else _HOST
        self._signed = None

    async def send(self, target: str, notification: Notification) -> PushAnswer:
        """Send one to an app on a device of Apple."""
        content = json.dumps(
            {
                "aps": {
                    "alert": {"title": notification.title, "body": notification.text},
                    "sound": "default",
                    # Those of one page are together. It is also all that the desktop app
                    # gets to see of one that is clicked while it is open.
                    "thread-id": str(notification.path),
                },
                # What the app opens on a tap.
                "path": str(notification.path),
            },
            ensure_ascii=False,
        ).encode()

        try:
            response = await self._post(
                f"https://{self._host}/3/device/{target}",
                headers={
                    "authorization": f"bearer {self._authorization()}",
                    "apns-topic": self._bundle_id,
                    "apns-push-type": "alert",
                    "apns-priority": "10",
                    # Past this Apple drops it.
                    "apns-expiration": str(
                        int(notification.expires_at.the_ts.timestamp())
                    ),
                },
                content=content,
                # Apple speaks nothing else.
                http2=True,
            )
        except httpx.HTTPError as err:
            LOGGER.warning("Could not reach %s: %s", self._host, type(err).__name__)
            return PushAnswer.TRY_AGAIN

        if response.is_success:
            return PushAnswer.SENT
        reason = self._reason_of(response)
        # The second is also what it says of a device that the other of its two servers knows.
        if response.status_code == 410 or reason == "BadDeviceToken":
            return PushAnswer.DEVICE_GONE
        if response.status_code == 429 or response.is_server_error:
            LOGGER.warning(
                "Apple answered a push with %d: %s", response.status_code, reason
            )
        else:
            # It refuses how we ask, which is ours to fix.
            LOGGER.error(
                "Apple refused a push with %d: %s", response.status_code, reason
            )
        return PushAnswer.TRY_AGAIN

    def _authorization(self) -> str:
        """Who we are, signed for Apple."""
        now = self._now()
        issued_at = now - now % _SIGNED_EVERY_SECONDS
        if self._signed is None or self._signed[0] != issued_at:
            token = jwt.encode(
                {"iss": self._key.team_id, "iat": issued_at},
                self._key.private_key,
                algorithm="ES256",
                headers={"kid": self._key.key_id},
            )
            self._signed = (issued_at, token)
        return self._signed[1]

    @staticmethod
    def _reason_of(response: httpx.Response) -> str:
        try:
            return str(response.json()["reason"])
        except (ValueError, KeyError, TypeError):
            return "no reason given"
