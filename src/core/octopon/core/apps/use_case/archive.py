"""Use case for archiving an app."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case_io import use_case_args
from jupiter.framework.utils.generic_crown_archiver import generic_crown_archiver
from octopon.core.apps.root import App, AppRepository
from octopon.core.archival_reason import OctoponArchivalReason
from octopon.core.builder.public import FindOpenQuickEditService
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponTransactionalOrganisationMutationUseCase,
)


@use_case_args
class ArchiveAppArgs(OctoponOrganisationArgs):
    """Archive app args."""

    ref_id: EntityId


class ArchiveAppUseCase(
    OctoponTransactionalOrganisationMutationUseCase[ArchiveAppArgs, None]
):
    """Put an app out of the way. It loses nothing, and can be restored."""

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: ArchiveAppArgs,
    ) -> None:
        """Execute the command's action."""
        await uow.get(AppRepository).lock(args.ref_id)
        app = await self._load_in_organisation(uow, App, args.ref_id)
        if await FindOpenQuickEditService().do_it(uow, app.ref_id) is not None:
            raise InputValidationError(
                "Accept or discard the open quick edit before you archive the app"
            )
        await generic_crown_archiver(
            context.domain_context,
            uow,
            progress_reporter,
            App,
            app.ref_id,
            OctoponArchivalReason.USER,
        )
