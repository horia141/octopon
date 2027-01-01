"""Use case for finding the devices of the user."""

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


@use_case_args
class FindDevicesArgs(UseCaseArgsBase):
    """Find devices args."""


@use_case_result
class FindDevicesResult(UseCaseResultBase):
    """Find devices result."""

    # The last seen first.
    devices: list[Device]


class FindDevicesUseCase(
    OctoponTransactionalLoggedInReadOnlyUseCase[FindDevicesArgs, FindDevicesResult]
):
    """Find the devices that the user uses ThoughtForge on."""

    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponLoggedInReadonlyContext,
        args: FindDevicesArgs,
    ) -> FindDevicesResult:
        """Execute the command's action."""
        devices = await uow.get_for(Device).find_all(parent_ref_id=context.user.ref_id)
        return FindDevicesResult(
            devices=sorted(
                devices,
                key=lambda it: (it.last_seen_on, it.created_time, it.ref_id.as_int()),
                reverse=True,
            )
        )
