"""Use case for trying again to make the source of an app."""

import logging

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.use_case_io import use_case_args
from octopon.core.apps.root import App
from octopon.core.apps.service.finish import FinishAppService
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponOrganisationMutationUseCase,
)

LOGGER = logging.getLogger(__name__)


@use_case_args
class FinishAppArgs(OctoponOrganisationArgs):
    """Finish app args."""

    ref_id: EntityId


class FinishAppUseCase(OctoponOrganisationMutationUseCase[FinishAppArgs, None]):
    """Try again to make the source of an app, if it is not ready."""

    async def _perform_mutation(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: FinishAppArgs,
    ) -> None:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            app = await self._load_in_organisation(uow, App, args.ref_id)
        try:
            app = await FinishAppService(self._ports).do_it(context.domain_context, app)
        except Exception as err:
            LOGGER.exception("Could not make the source of the app %s", app.ref_id)
            raise InputValidationError(
                "That did not work either. We also try again by ourselves, every hour."
            ) from err
        await progress_reporter.mark_updated(app)
