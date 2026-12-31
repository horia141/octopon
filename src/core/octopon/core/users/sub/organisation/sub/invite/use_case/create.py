"""Use case for inviting somebody to an organisation."""

import contextlib

from jupiter.framework.errors import InputValidationError
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case import mutation_use_case
from jupiter.framework.use_case_io import (
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.common.email_address import EmailAddress
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponTransactionalOrganisationMutationUseCase,
)
from octopon.core.users.root import User, UserNotFoundError, UserRepository
from octopon.core.users.sub.organisation.root import OrganisationRepository
from octopon.core.users.sub.organisation.sub.invite.note import InviteNote
from octopon.core.users.sub.organisation.sub.invite.root import Invite
from octopon.core.users.sub.organisation.sub.invite.status import InviteStatus
from octopon.core.users.sub.organisation.sub.invite.summary import InviteSummary
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.root import Membership


@use_case_args
class CreateInviteArgs(OctoponOrganisationArgs):
    """Create invite args."""

    email_address: EmailAddress
    role: OrganisationRole
    note: InviteNote | None


@use_case_result
class CreateInviteResult(UseCaseResultBase):
    """Create invite result."""

    new_invite: InviteSummary


@mutation_use_case(OrganisationRole.OWNER)
class CreateInviteUseCase(
    OctoponTransactionalOrganisationMutationUseCase[
        CreateInviteArgs, CreateInviteResult
    ]
):
    """Invite somebody to an organisation.

    Only an account with this email address can use the invite. We do not send
    it: whoever makes it sends the link.
    """

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: CreateInviteArgs,
    ) -> CreateInviteResult:
        """Execute the command's action."""
        await uow.get(OrganisationRepository).lock(context.organisation.ref_id)

        memberships = await uow.get_for(Membership).find_all_generic(
            parent_ref_id=context.organisation.ref_id
        )
        users = await uow.get_for(User).find_all(
            filter_ref_ids=[membership.user_ref_id for membership in memberships]
        )
        if any(user.email_address.is_same_as(args.email_address) for user in users):
            raise InputValidationError(f"{args.email_address} is a member already.")

        with contextlib.suppress(UserNotFoundError):
            user = await uow.get(UserRepository).load_by_email_address(
                args.email_address, allow_archived=True
            )
            if user.archived:
                raise InputValidationError(
                    f"{args.email_address} is of an account that was closed, "
                    "and cannot be used again."
                )

        right_now = context.domain_context.action_timestamp
        invites = await uow.get_for(Invite).find_all_generic(
            parent_ref_id=context.organisation.ref_id
        )
        if any(
            invite.email_address.is_same_as(args.email_address)
            and invite.status_at(right_now) == InviteStatus.PENDING
            for invite in invites
        ):
            raise InputValidationError(
                f"{args.email_address} has a pending invite already. "
                "Revoke it first to make a new one."
            )

        new_invite = await uow.get_for(Invite).create(
            Invite.new_invite(
                context.domain_context,
                organisation_ref_id=context.organisation.ref_id,
                invited_by_user_ref_id=context.user.ref_id,
                email_address=args.email_address,
                role=args.role,
                note=args.note,
            )
        )
        return CreateInviteResult(
            new_invite=InviteSummary.from_invite(new_invite, right_now)
        )
