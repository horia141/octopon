"""Use case for taking back an invite to an organisation."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case import mutation_use_case
from jupiter.framework.use_case_io import use_case_args
from octopon.core.archival_reason import OctoponArchivalReason
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponTransactionalOrganisationMutationUseCase,
)
from octopon.core.users.sub.organisation.root import OrganisationRepository
from octopon.core.users.sub.organisation.sub.invite.root import Invite
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole


@use_case_args
class RevokeInviteArgs(OctoponOrganisationArgs):
    """Revoke invite args."""

    ref_id: EntityId


@mutation_use_case(OrganisationRole.OWNER)
class RevokeInviteUseCase(
    OctoponTransactionalOrganisationMutationUseCase[RevokeInviteArgs, None]
):
    """Take back an invite that nobody used yet. Its link stops working."""

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: RevokeInviteArgs,
    ) -> None:
        """Execute the command's action."""
        # Somebody could be using it right now.
        await uow.get(OrganisationRepository).lock(context.organisation.ref_id)
        invite = await self._load_in_organisation(uow, Invite, args.ref_id)
        invite.check_can_be_used(context.domain_context.action_timestamp)
        await uow.get_for(Invite).save(
            invite.mark_archived(context.domain_context, OctoponArchivalReason.USER)
        )
