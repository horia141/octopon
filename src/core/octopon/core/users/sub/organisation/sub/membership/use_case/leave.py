"""Use case for leaving an organisation."""

from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case_io import use_case_args
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponTransactionalOrganisationMutationUseCase,
)
from octopon.core.users.sub.organisation.service.keep_an_owner import KeepAnOwnerService
from octopon.core.users.sub.organisation.sub.membership.root import Membership


@use_case_args
class LeaveOrganisationArgs(OctoponOrganisationArgs):
    """Leave organisation args."""


class LeaveOrganisationUseCase(
    OctoponTransactionalOrganisationMutationUseCase[LeaveOrganisationArgs, None]
):
    """Leave an organisation. Whoever is its only owner cannot."""

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: LeaveOrganisationArgs,
    ) -> None:
        """Execute the command's action."""
        await KeepAnOwnerService().do_it(uow, context.membership)
        await uow.get_for(Membership).remove(
            context.domain_context, context.membership.ref_id
        )
