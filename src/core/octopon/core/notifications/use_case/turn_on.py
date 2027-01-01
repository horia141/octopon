"""Use case for turning notifications on for the device that the user is on."""

from jupiter.framework.errors import InputValidationError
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
    DeviceNotificationSettings,
    DeviceNotificationSettingsRepository,
)
from octopon.core.notifications.push_address import PushAddress
from octopon.core.notifications.service.take_over_address import (
    TakeOverAddressService,
)
from octopon.core.users.public import DeviceId, LoadCurrentDeviceService


@use_case_args
class TurnOnNotificationsArgs(UseCaseArgsBase):
    """Turn on notifications args."""

    device_id: DeviceId
    push_address: PushAddress


@mutation_use_case(
    only_for_globally=[OctoponNotificationsBackend.PUSH],
)
class TurnOnNotificationsUseCase(
    OctoponTransactionalLoggedInMutationUseCase[TurnOnNotificationsArgs, None]
):
    """Turn notifications on for the device that the user is on."""

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: TurnOnNotificationsArgs,
    ) -> None:
        """Execute the command's action."""
        ctx = context.domain_context
        device = await LoadCurrentDeviceService().do_it(
            uow, context.user.ref_id, args.device_id
        )
        if device is None:
            raise InputValidationError(
                "Load the page again on this device, and then retry"
            )

        await TakeOverAddressService().do_it(ctx, uow, device.ref_id, args.push_address)
        repository = uow.get(DeviceNotificationSettingsRepository)
        settings = await repository.load_by_key_optional(device.ref_id)
        if settings is None:
            await repository.create(
                DeviceNotificationSettings.new_device_notification_settings(
                    ctx,
                    device_ref_id=device.ref_id,
                    user_ref_id=context.user.ref_id,
                    push_address=args.push_address,
                )
            )
        else:
            await repository.save(settings.turn_on(ctx, args.push_address))
