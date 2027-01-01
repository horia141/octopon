"""Use case for noting where the device that the user is on gets its pushes now."""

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
from octopon.core.notifications.push_address import PushAddress
from octopon.core.notifications.service.take_over_address import (
    TakeOverAddressService,
)
from octopon.core.users.public import DeviceId, LoadCurrentDeviceService


@use_case_args
class ReconnectNotificationsArgs(UseCaseArgsBase):
    """Reconnect notifications args."""

    device_id: DeviceId
    push_address: PushAddress


@mutation_use_case(
    only_for_globally=[OctoponNotificationsBackend.PUSH],
)
class ReconnectNotificationsUseCase(
    OctoponTransactionalLoggedInMutationUseCase[ReconnectNotificationsArgs, None]
):
    """Note where the device that the user is on gets its pushes now.

    The page asks for this by itself, after the user signs in again or when the push
    service moved the device. So it turns nothing on: for a device the user never turned
    notifications on for, it only ends those of whoever was there before.
    """

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: ReconnectNotificationsArgs,
    ) -> None:
        """Execute the command's action."""
        ctx = context.domain_context
        device = await LoadCurrentDeviceService().do_it(
            uow, context.user.ref_id, args.device_id
        )
        if device is None:
            return
        # Their session may have run out, and then they never signed out.
        await TakeOverAddressService().do_it(ctx, uow, device.ref_id, args.push_address)
        repository = uow.get(DeviceNotificationSettingsRepository)
        settings = await repository.load_by_key_optional(device.ref_id)
        if settings is not None:
            await repository.save(settings.connect(ctx, args.push_address))
