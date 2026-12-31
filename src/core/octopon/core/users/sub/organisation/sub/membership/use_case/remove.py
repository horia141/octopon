"""Use case for removing somebody from an organisation."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case import mutation_use_case
from jupiter.framework.use_case_io import use_case_args
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponTransactionalOrganisationMutationUseCase,
)
from octopon.core.users.sub.organisation.service.keep_an_owner import KeepAnOwnerService
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.root import Membership


@use_case_args
class RemoveMemberArgs(OctoponOrganisationArgs):
    """Remove member args."""

    ref_id: EntityId


@mutation_use_case(OrganisationRole.OWNER)
class RemoveMemberUseCase(
    OctoponTransactionalOrganisationMutationUseCase[RemoveMemberArgs, None]
):
    """Remove somebody from an organisation. They keep their account, and can be invited again."""

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: RemoveMemberArgs,
    ) -> None:
        """Execute the command's action."""
        membership = await self._load_in_organisation(uow, Membership, args.ref_id)
        await KeepAnOwnerService().do_it(uow, membership)
        await uow.get_for(Membership).remove(context.domain_context, membership.ref_id)
