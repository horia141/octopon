"""Use case for loading which devices of the user get notifications."""

from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case import readonly_use_case
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.backend_blend import OctoponNotificationsBackend
from octopon.core.config import (
    OctoponLoggedInReadonlyContext,
    OctoponTransactionalLoggedInReadOnlyUseCase,
)
from octopon.core.notifications.device_notification_settings import (
    DeviceNotificationSettingsRepository,
)
from octopon.core.notifications.device_notifications import DeviceNotifications
from octopon.core.notifications.push_channel import PushChannel


@use_case_args
class LoadNotificationsArgs(UseCaseArgsBase):
    """Load notifications args."""


@use_case_result
class LoadNotificationsResult(UseCaseResultBase):
    """Load notifications result."""

    # Only of the devices that the user ever turned notifications on for.
    devices: list[DeviceNotifications]
    # The channels that notifications can be turned on with here.
    channels: list[PushChannel]
    # What a browser subscribes with. None if there is no web push.
    web_push_public_key: str | None


@readonly_use_case(
    only_for_globally=[OctoponNotificationsBackend.PUSH],
)
class LoadNotificationsUseCase(
    OctoponTransactionalLoggedInReadOnlyUseCase[
        LoadNotificationsArgs, LoadNotificationsResult
    ]
):
    """Load which devices of the user get notifications, and how to turn them on."""

    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponLoggedInReadonlyContext,
        args: LoadNotificationsArgs,
    ) -> LoadNotificationsResult:
        """Execute the command's action."""
        devices = await uow.get(DeviceNotificationSettingsRepository).find_all_for_user(
            context.user.ref_id
        )
        return LoadNotificationsResult(
            devices=[DeviceNotifications.from_settings(it) for it in devices],
            channels=self._ports.notification_sender.channels,
            web_push_public_key=self._ports.notification_sender.web_push_public_key,
        )
