"""Use case for loading a device of the user."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.config import (
    OctoponLoggedInReadonlyContext,
    OctoponTransactionalLoggedInReadOnlyUseCase,
)
from octopon.core.users.sub.device.root import Device
from octopon.core.users.sub.device.service.load_for_user import (
    LoadDeviceForUserService,
)


@use_case_args
class LoadDeviceArgs(UseCaseArgsBase):
    """Load device args."""

    ref_id: EntityId


@use_case_result
class LoadDeviceResult(UseCaseResultBase):
    """Load device result."""

    device: Device


class LoadDeviceUseCase(
    OctoponTransactionalLoggedInReadOnlyUseCase[LoadDeviceArgs, LoadDeviceResult]
):
    """Load a device of the user."""

    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponLoggedInReadonlyContext,
        args: LoadDeviceArgs,
    ) -> LoadDeviceResult:
        """Execute the command's action."""
        return LoadDeviceResult(
            device=await LoadDeviceForUserService().do_it(
                uow, context.user.ref_id, args.ref_id
            )
        )
