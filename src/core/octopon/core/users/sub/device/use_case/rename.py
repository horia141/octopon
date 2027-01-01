"""Use case for renaming a device of the user."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponTransactionalLoggedInMutationUseCase,
)
from octopon.core.users.sub.device.name import DeviceName
from octopon.core.users.sub.device.root import Device
from octopon.core.users.sub.device.service.load_for_user import (
    LoadDeviceForUserService,
)


@use_case_args
class RenameDeviceArgs(UseCaseArgsBase):
    """Rename device args."""

    ref_id: EntityId
    name: DeviceName


class RenameDeviceUseCase(
    OctoponTransactionalLoggedInMutationUseCase[RenameDeviceArgs, None]
):
    """Give a device of the user a name that they picked."""

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: RenameDeviceArgs,
    ) -> None:
        """Execute the command's action."""
        device = await LoadDeviceForUserService().do_it(
            uow, context.user.ref_id, args.ref_id
        )
        await uow.get_for(Device).save(device.rename(context.domain_context, args.name))
