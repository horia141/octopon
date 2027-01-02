"""Use case for finishing what we were stopped at with apps."""

import logging

from jupiter.framework.use_case import background_mutation_use_case
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.apps.root import App
from octopon.core.apps.service.finish import FinishAppService
from octopon.core.apps.status import AppStatus
from octopon.core.builder.public import FinishAcceptingDoAllService
from octopon.core.config import (
    OctoponBackgroundMutationContext,
    OctoponBackgroundMutationUseCase,
)

LOGGER = logging.getLogger(__name__)


@use_case_args
class FinishAppsDoAllArgs(UseCaseArgsBase):
    """Finish apps do all args."""


@background_mutation_use_case("0 * * * *")
class FinishAppsDoAllUseCase(
    OctoponBackgroundMutationUseCase[FinishAppsDoAllArgs, None]
):
    """Finish what we were stopped at with apps.

    That is the source of every app that is not ready, also of the archived ones, and the change
    of every quick edit that was accepted.
    """

    async def _execute(
        self, context: OctoponBackgroundMutationContext, args: FinishAppsDoAllArgs
    ) -> None:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            apps = await uow.get_for(App).find_all_generic(
                allow_archived=True, status=[AppStatus.CREATING]
            )

        LOGGER.info("Finishing %d apps", len(apps))
        finished = 0
        for app in apps:
            # Each on its own, so that one that fails does not keep the others.
            try:
                await FinishAppService(self._ports).do_it(context.domain_context, app)
                finished += 1
            except Exception:
                LOGGER.exception("Could not make the source of the app %s", app.ref_id)
        LOGGER.info("Finished %d apps", finished)

        accepted = await FinishAcceptingDoAllService(self._ports).do_it(
            context.domain_context
        )
        LOGGER.info("Put %d accepted quick edits in their apps", accepted)
