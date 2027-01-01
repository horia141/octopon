"""Use case for no longer sending anything to the device that the user is on."""

from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case import mutation_use_case
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.backend_blend import OctoponNotificationsBackend
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponTransactionalLoggedInMutationUseCase,
)
from octopon.core.notifications.device_notification_settings import (
    DeviceNotificationSettingsRepository,
)
from octopon.core.users.public import DeviceId, LoadCurrentDeviceService


@use_case_args
class DisconnectNotificationsArgs(UseCaseArgsBase):
    """Disconnect notifications args."""

    device_id: DeviceId


@mutation_use_case(
    only_for_globally=[OctoponNotificationsBackend.PUSH],
)
class DisconnectNotificationsUseCase(
    OctoponTransactionalLoggedInMutationUseCase[DisconnectNotificationsArgs, None]
):
    """Stop sending anything to the device that the user is on.

    For when they sign out. It stays on, for when they are back.
    """

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: DisconnectNotificationsArgs,
    ) -> None:
        """Execute the command's action."""
        device = await LoadCurrentDeviceService().do_it(
            uow, context.user.ref_id, args.device_id
        )
        if device is None:
            return
        repository = uow.get(DeviceNotificationSettingsRepository)
        settings = await repository.load_by_key_optional(device.ref_id)
        if settings is not None:
            await repository.save(settings.disconnect(context.domain_context))
