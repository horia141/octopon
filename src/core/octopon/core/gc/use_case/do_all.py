"""Use case for deleting what nobody needs any more."""

import logging

from jupiter.framework.use_case import background_mutation_use_case
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.config import (
    OctoponBackgroundMutationContext,
    OctoponBackgroundMutationUseCase,
)
from octopon.core.users.public import RemoveUnseenDevicesService, User

LOGGER = logging.getLogger(__name__)


@use_case_args
class GCDoAllArgs(UseCaseArgsBase):
    """GC do all args."""


@background_mutation_use_case("0 3 * * *")
class GCDoAllUseCase(OctoponBackgroundMutationUseCase[GCDoAllArgs, None]):
    """Delete what nobody needs any more, of every user. So far that is old devices."""

    async def _execute(
        self, context: OctoponBackgroundMutationContext, args: GCDoAllArgs
    ) -> None:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            users = await uow.get_for(User).find_all()

        LOGGER.info("Looking for devices that %d users stopped using", len(users))
        removed = 0
        for user in users:
            # Each on its own, so that one that fails does not keep the others.
            try:
                async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
                    removed += await RemoveUnseenDevicesService().do_it(
                        context.domain_context, uow, user
                    )
            except Exception:
                LOGGER.exception("Could not clean up after the user %s", user.ref_id)
        LOGGER.info("Deleted %d devices", removed)
