"""Use case for deleting an app."""

import logging

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.use_case import mutation_use_case
from jupiter.framework.use_case_io import use_case_args
from jupiter.framework.utils.generic_crown_remover import generic_crown_remover
from octopon.core.apps.root import App
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponOrganisationMutationUseCase,
)
from octopon.core.users.public import OrganisationRole

LOGGER = logging.getLogger(__name__)


@use_case_args
class RemoveAppArgs(OctoponOrganisationArgs):
    """Remove app args."""

    ref_id: EntityId


@mutation_use_case(OrganisationRole.OWNER)
class RemoveAppUseCase(OctoponOrganisationMutationUseCase[RemoveAppArgs, None]):
    """Delete an archived app and its source, for good."""

    async def _perform_mutation(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: RemoveAppArgs,
    ) -> None:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            app = await self._load_in_organisation(uow, App, args.ref_id)
            if not app.archived:
                raise InputValidationError("Archive the app before you delete it")
            await generic_crown_remover(
                context.domain_context, uow, progress_reporter, App, app.ref_id
            )

        # Once it is gone for sure. What stays behind here is deleted once a day.
        try:
            await self._ports.need_app_source().remove(app.source_key)
        except Exception:
            LOGGER.exception("Could not delete the source of the app %s", app.ref_id)
