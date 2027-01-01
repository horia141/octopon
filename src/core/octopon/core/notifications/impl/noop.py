"""A sender for where there are no notifications."""

from octopon.core.notifications.notification import Notification
from octopon.core.notifications.notification_sender import NotificationSender
from octopon.core.notifications.push_address import PushAddress
from octopon.core.notifications.push_answer import PushAnswer
from octopon.core.notifications.push_channel import PushChannel


class NoOpNotificationSender(NotificationSender):
    """Sends nothing, and offers no channel to turn notifications on with."""

    @property
    def channels(self) -> list[PushChannel]:
        """There are none."""
        return []

    @property
    def web_push_public_key(self) -> str | None:
        """There is none."""
        return None

    async def send(
        self, address: PushAddress, notification: Notification
    ) -> PushAnswer:
        """Send nothing."""
        _ = address, notification
        return PushAnswer.SENT
