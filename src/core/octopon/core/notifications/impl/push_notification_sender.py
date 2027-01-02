"""The sender that reaches a device through the channel of its address."""

import logging
from typing import Final, assert_never

from jupiter.framework.time_provider import TimeProvider
from octopon.core.notifications.impl.apple_push import ApplePush
from octopon.core.notifications.impl.apple_push_key import ApplePushKey
from octopon.core.notifications.impl.firebase_account import FirebaseAccount
from octopon.core.notifications.impl.firebase_push import FirebasePush
from octopon.core.notifications.impl.web_push import WebPush
from octopon.core.notifications.impl.web_push_key import WebPushKey
from octopon.core.notifications.notification import Notification
from octopon.core.notifications.notification_sender import NotificationSender
from octopon.core.notifications.push_address import PushAddress
from octopon.core.notifications.push_answer import PushAnswer
from octopon.core.notifications.push_channel import PushChannel

LOGGER = logging.getLogger(__name__)


class PushNotificationSender(NotificationSender):
    """Sends a notification through the channel of the address that it is for."""

    # None where the keys of the channel are not there.
    _web_push: Final[WebPush | None]
    _apple_push: Final[ApplePush | None]
    _firebase_push: Final[FirebasePush | None]

    def __init__(
        self,
        web_push: WebPush | None,
        apple_push: ApplePush | None,
        firebase_push: FirebasePush | None,
    ) -> None:
        """Constructor."""
        self._web_push = web_push
        self._apple_push = apple_push
        self._firebase_push = firebase_push

    @staticmethod
    def with_keys(
        time_provider: TimeProvider,
        *,
        web_push_private_key: str,
        web_push_contact_url: str,
        apple_team_id: str,
        apple_push_key_id: str,
        apple_push_private_key: str,
        apple_app_id: str,
        is_apple_sandbox: bool,
        firebase_service_account: str,
    ) -> "PushNotificationSender":
        """One for the channels that there are keys of, which has to be one at least.

        The config has a fake key for the others.
        """
        web_push = apple_push = firebase_push = None
        if _is_real(web_push_private_key):
            web_push = WebPush(
                WebPushKey.from_base64url(web_push_private_key.strip()),
                web_push_contact_url,
                time_provider,
            )
        if _is_real(apple_push_key_id) or _is_real(apple_push_private_key):
            of_apple = (apple_team_id, apple_push_key_id, apple_push_private_key)
            if not all(map(_is_real, of_apple)):
                raise Exception(
                    "APPLE_PUSH_KEY_ID, APPLE_PUSH_PRIVATE_KEY and APPLE_TEAM_ID go "
                    "together"
                )
            apple_push = ApplePush(
                ApplePushKey.from_pem(*map(str.strip, of_apple)),
                apple_app_id,
                time_provider,
                is_sandbox=is_apple_sandbox,
            )
        if _is_real(firebase_service_account):
            firebase_push = FirebasePush(
                FirebaseAccount.from_json(firebase_service_account), time_provider
            )
        if web_push is None and apple_push is None and firebase_push is None:
            raise Exception(
                "A real WEB_PUSH_PRIVATE_KEY, APPLE_PUSH_PRIVATE_KEY or "
                "FIREBASE_SERVICE_ACCOUNT is required when NOTIFICATIONS=push. "
                "To make the first: mise run generate-web-push-key"
            )
        return PushNotificationSender(web_push, apple_push, firebase_push)

    @property
    def channels(self) -> list[PushChannel]:
        """Those that we have the keys of."""
        return [it for it in PushChannel if self._service_of(it) is not None]

    @property
    def web_push_public_key(self) -> str | None:
        """What a browser subscribes with."""
        return None if self._web_push is None else self._web_push.public_key

    async def send(
        self, address: PushAddress, notification: Notification
    ) -> PushAnswer:
        """Send one, and say what came of it."""
        service = self._service_of(address.channel)
        if service is None:
            # Its keys were there when the device was turned on, and may come back.
            LOGGER.error("There are no keys to send to %s with", address.channel.value)
            return PushAnswer.TRY_AGAIN
        return await service.send(address.target, notification)

    def _service_of(
        self, channel: PushChannel
    ) -> WebPush | ApplePush | FirebasePush | None:
        if channel == PushChannel.WEB_PUSH:
            return self._web_push
        elif channel == PushChannel.APPLE:
            return self._apple_push
        elif channel == PushChannel.FIREBASE:
            return self._firebase_push
        else:
            assert_never(channel)


def _is_real(key: str) -> bool:
    """Whether this is a key, and not the fake one that is in git."""
    return key.strip() not in ("", "FAKEFAKE")
