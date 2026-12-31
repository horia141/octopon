"""Use case for changing what a member may do."""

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
class ChangeMemberRoleArgs(OctoponOrganisationArgs):
    """Change member role args."""

    ref_id: EntityId
    role: OrganisationRole


@mutation_use_case(OrganisationRole.OWNER)
class ChangeMemberRoleUseCase(
    OctoponTransactionalOrganisationMutationUseCase[ChangeMemberRoleArgs, None]
):
    """Change what a member may do. An owner can do it to themselves too."""

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: ChangeMemberRoleArgs,
    ) -> None:
        """Execute the command's action."""
        membership = await self._load_in_organisation(uow, Membership, args.ref_id)
        if args.role != OrganisationRole.OWNER:
            await KeepAnOwnerService().do_it(uow, membership)
        await uow.get_for(Membership).save(
            membership.change_role(context.domain_context, args.role)
        )
