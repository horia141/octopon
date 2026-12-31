"""Use case for changing an app."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.update_action import UpdateAction
from jupiter.framework.use_case_io import use_case_args
from octopon.core.apps.description import AppDescription
from octopon.core.apps.name import AppName
from octopon.core.apps.root import App
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponTransactionalOrganisationMutationUseCase,
)


@use_case_args
class UpdateAppArgs(OctoponOrganisationArgs):
    """Update app args."""

    ref_id: EntityId
    name: UpdateAction[AppName]
    description: UpdateAction[AppDescription | None]


class UpdateAppUseCase(
    OctoponTransactionalOrganisationMutationUseCase[UpdateAppArgs, None]
):
    """Change the name or the description of an app."""

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: UpdateAppArgs,
    ) -> None:
        """Execute the command's action."""
        app = await self._load_in_organisation(uow, App, args.ref_id)
        app = await uow.get_for(App).save(
            app.update(
                context.domain_context, name=args.name, description=args.description
            )
        )
        await progress_reporter.mark_updated(app)
