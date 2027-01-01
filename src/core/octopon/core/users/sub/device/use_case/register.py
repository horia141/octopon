"""Use case for registering the device that the user is on."""

from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.app import AppDistribution, AppPlatform, AppShell, AppVersion
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponTransactionalLoggedInMutationUseCase,
)
from octopon.core.users.root import UserRepository
from octopon.core.users.sub.device.device_id import DeviceId
from octopon.core.users.sub.device.name import DeviceName
from octopon.core.users.sub.device.root import Device


@use_case_args
class RegisterDeviceArgs(UseCaseArgsBase):
    """Register device args."""

    device_id: DeviceId
    default_name: DeviceName
    app_shell: AppShell
    app_platform: AppPlatform
    app_distribution: AppDistribution
    app_version: AppVersion


@use_case_result
class RegisterDeviceResult(UseCaseResultBase):
    """Register device result."""

    device: Device


class RegisterDeviceUseCase(
    OctoponTransactionalLoggedInMutationUseCase[
        RegisterDeviceArgs, RegisterDeviceResult
    ]
):
    """Note that the user is on a device today, be it new or seen before."""

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: RegisterDeviceArgs,
    ) -> RegisterDeviceResult:
        """Execute the command's action."""
        ctx = context.domain_context
        # Two tabs that open together both say so, and the device is there once.
        user = await uow.get(UserRepository).load_to_change(context.user.ref_id)
        today = user.local_date(ctx.action_timestamp)
        seen_before = {
            it.device_id: it
            for it in await uow.get_for(Device).find_all(parent_ref_id=user.ref_id)
        }

        device = seen_before.get(args.device_id)
        if device is None:
            device = await uow.get_for(Device).create(
                Device.new_device(
                    ctx,
                    user_ref_id=user.ref_id,
                    device_id=args.device_id,
                    default_name=args.default_name,
                    app_shell=args.app_shell,
                    app_platform=args.app_platform,
                    app_distribution=args.app_distribution,
                    app_version=args.app_version,
                    today=today,
                )
            )
        else:
            device = await uow.get_for(Device).save(
                device.see_again(
                    ctx,
                    default_name=args.default_name,
                    app_shell=args.app_shell,
                    app_platform=args.app_platform,
                    app_distribution=args.app_distribution,
                    app_version=args.app_version,
                    today=today,
                )
            )
        return RegisterDeviceResult(device=device)
