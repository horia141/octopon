"""Use case for deleting what nobody needs any more."""

import logging

from jupiter.framework.use_case import background_mutation_use_case
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.apps.public import RemoveLeftOverSourcesService
from octopon.core.builder.public import RemoveLeftOverQuickEditsService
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
    """Delete what nobody needs any more.

    That is old devices, the sources of deleted apps, and what is left of quick edits.
    """

    async def _execute(
        self, context: OctoponBackgroundMutationContext, args: GCDoAllArgs
    ) -> None:
        """Execute the command's action."""
        await self._remove_unseen_devices(context)
        await self._remove_left_over_sources()
        await self._remove_left_over_quick_edits(context)

    async def _remove_unseen_devices(
        self, context: OctoponBackgroundMutationContext
    ) -> None:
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

    async def _remove_left_over_sources(self) -> None:
        LOGGER.info("Looking for the sources of apps that are gone")
        try:
            removed = await RemoveLeftOverSourcesService(self._ports).do_it()
        except Exception:
            LOGGER.exception("Could not clean up after the apps that are gone")
        else:
            LOGGER.info("Deleted %d sources", removed)

    async def _remove_left_over_quick_edits(
        self, context: OctoponBackgroundMutationContext
    ) -> None:
        LOGGER.info("Looking for what is left of quick edits")
        removed = await RemoveLeftOverQuickEditsService(self._ports).do_it(
            context.domain_context
        )
        LOGGER.info("Deleted %d quick edits", removed)
