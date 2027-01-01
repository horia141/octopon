"""Use case for joining an organisation with an invite."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponTransactionalLoggedInMutationUseCase,
)
from octopon.core.users.sub.organisation.root import OrganisationRepository
from octopon.core.users.sub.organisation.sub.invite.external_id import InviteExternalId
from octopon.core.users.sub.organisation.sub.invite.root import Invite, InviteRepository
from octopon.core.users.sub.organisation.sub.membership.root import Membership


@use_case_args
class AcceptInviteArgs(UseCaseArgsBase):
    """Accept invite args."""

    external_id: InviteExternalId


@use_case_result
class AcceptInviteResult(UseCaseResultBase):
    """Accept invite result."""

    # The one that they are in now.
    organisation_ref_id: EntityId


class AcceptInviteUseCase(
    OctoponTransactionalLoggedInMutationUseCase[AcceptInviteArgs, AcceptInviteResult]
):
    """Join an organisation with an invite, which has to be for the address of the account.

    Like all that needs somebody to be signed in, it only works once they
    verified that address, where that is asked of them.
    """

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: AcceptInviteArgs,
    ) -> AcceptInviteResult:
        """Execute the command's action."""
        invites = uow.get(InviteRepository)
        organisation_ref_id = (
            await invites.load_by_external_id(args.external_id)
        ).parent_ref_id
        # Somebody could be using or revoking it right now, so it is looked at after that.
        await uow.get(OrganisationRepository).lock(organisation_ref_id)
        invite = await invites.load_by_external_id(args.external_id)

        used_invite = invite.mark_used(context.domain_context, context.user.ref_id)
        if not invite.email_address.is_same_as(context.user.email_address):
            raise InputValidationError("This invite is for another email address.")

        await uow.get_for(Invite).save(used_invite)
        await uow.get_for(Membership).create(
            Membership.new_membership(
                context.domain_context,
                organisation_ref_id=organisation_ref_id,
                user_ref_id=context.user.ref_id,
                role=invite.role,
            )
        )
        return AcceptInviteResult(organisation_ref_id=organisation_ref_id)
