"""Use case for deleting an app."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case import mutation_use_case
from jupiter.framework.use_case_io import use_case_args
from jupiter.framework.utils.generic_crown_remover import generic_crown_remover
from octopon.core.apps.root import App
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponTransactionalOrganisationMutationUseCase,
)
from octopon.core.users.public import OrganisationRole


@use_case_args
class RemoveAppArgs(OctoponOrganisationArgs):
    """Remove app args."""

    ref_id: EntityId


@mutation_use_case(OrganisationRole.OWNER)
class RemoveAppUseCase(
    OctoponTransactionalOrganisationMutationUseCase[RemoveAppArgs, None]
):
    """Delete an archived app, for good."""

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: RemoveAppArgs,
    ) -> None:
        """Execute the command's action."""
        app = await self._load_in_organisation(uow, App, args.ref_id)
        if not app.archived:
            raise InputValidationError("Archive the app before you delete it")
        await generic_crown_remover(
            context.domain_context, uow, progress_reporter, App, app.ref_id
        )
