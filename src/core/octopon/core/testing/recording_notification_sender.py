"""A notification sender that keeps what it was asked to send, for tests to read."""

from dataclasses import dataclass, field

from octopon.core.notifications.notification import Notification
from octopon.core.notifications.notification_sender import NotificationSender
from octopon.core.notifications.push_address import PushAddress
from octopon.core.notifications.push_answer import PushAnswer
from octopon.core.notifications.push_channel import PushChannel

A_WEB_PUSH_PUBLIC_KEY = "the-public-key-of-the-tests"


@dataclass
class RecordingNotificationSender(NotificationSender):
    """Sends nothing, keeps everything, and answers what it is told to."""

    sent: list[tuple[PushAddress, Notification]] = field(default_factory=list)
    # What to answer to the next pushes, in order. After those, all are sent.
    answers: list[PushAnswer] = field(default_factory=list)

    @property
    def channels(self) -> list[PushChannel]:
        """All that there are."""
        return list(PushChannel)

    @property
    def web_push_public_key(self) -> str | None:
        """A key that nobody has the private half of."""
        return A_WEB_PUSH_PUBLIC_KEY

    async def send(
        self, address: PushAddress, notification: Notification
    ) -> PushAnswer:
        """Keep the notification."""
        self.sent.append((address, notification))
        return self.answers.pop(0) if self.answers else PushAnswer.SENT
