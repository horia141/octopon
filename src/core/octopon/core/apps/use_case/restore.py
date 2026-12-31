"""Use case for restoring an archived app."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case_io import use_case_args
from octopon.core.apps.root import App
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponTransactionalOrganisationMutationUseCase,
)


@use_case_args
class RestoreAppArgs(OctoponOrganisationArgs):
    """Restore app args."""

    ref_id: EntityId


class RestoreAppUseCase(
    OctoponTransactionalOrganisationMutationUseCase[RestoreAppArgs, None]
):
    """Bring an app back from the archive, as it was."""

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: RestoreAppArgs,
    ) -> None:
        """Execute the command's action."""
        app = await self._load_in_organisation(uow, App, args.ref_id)
        app = await uow.get_for(App).save(app.restore(context.domain_context))
        await progress_reporter.mark_updated(app)
