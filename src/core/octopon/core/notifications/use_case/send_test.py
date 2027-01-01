"""Use case for sending a test notification to a device."""

from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.use_case import mutation_use_case
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.backend_blend import OctoponNotificationsBackend
from octopon.core.common.url_path import UrlPath
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponLoggedInMutationUseCase,
)
from octopon.core.notifications.device_notification_settings import (
    DeviceNotificationSettingsRepository,
)
from octopon.core.notifications.notification import Notification
from octopon.core.notifications.push_answer import PushAnswer
from octopon.core.notifications.service.send_to_device import SendToDeviceService
from octopon.core.users.public import LoadDeviceForUserService

_EXPIRES_AFTER_MINS: Final[int] = 10


@use_case_args
class SendTestNotificationArgs(UseCaseArgsBase):
    """Send test notification args."""

    device_ref_id: EntityId


@use_case_result
class SendTestNotificationResult(UseCaseResultBase):
    """Send test notification result."""

    answer: PushAnswer


@mutation_use_case(
    only_for_globally=[OctoponNotificationsBackend.PUSH],
)
class SendTestNotificationUseCase(
    OctoponLoggedInMutationUseCase[SendTestNotificationArgs, SendTestNotificationResult]
):
    """Send a test notification to a device, to see that it gets there."""

    async def _perform_mutation(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: SendTestNotificationArgs,
    ) -> SendTestNotificationResult:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            device = await LoadDeviceForUserService().do_it(
                uow, context.user.ref_id, args.device_ref_id
            )
            settings = await uow.get(
                DeviceNotificationSettingsRepository
            ).load_by_key_optional(device.ref_id)
        if settings is None or not settings.is_on or settings.push_address is None:
            raise InputValidationError("Notifications are off on this device")

        ctx = context.domain_context
        answer = await SendToDeviceService(
            self._ports.domain_storage_engine, self._ports.notification_sender
        ).do_it(
            ctx,
            device.ref_id,
            settings.push_address,
            Notification(
                title="It works",
                text=(
                    f"This is how {self._global_properties.public_name} reaches you "
                    "on this device."
                ),
                path=UrlPath("/app"),
                expires_at=ctx.action_timestamp.add_minutes(_EXPIRES_AFTER_MINS),
            ),
        )
        return SendTestNotificationResult(answer=answer)
