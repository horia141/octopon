"""The sender that reaches a device through the channel of its address."""

import logging
from typing import Final, assert_never

from octopon.core.notifications.impl.apple_push import ApplePush
from octopon.core.notifications.impl.firebase_push import FirebasePush
from octopon.core.notifications.impl.web_push import WebPush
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
