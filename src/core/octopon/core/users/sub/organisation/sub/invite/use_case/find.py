"""Use case for finding the invites to an organisation."""

from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case import readonly_use_case
from jupiter.framework.use_case_io import (
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationReadonlyContext,
    OctoponTransactionalOrganisationReadOnlyUseCase,
)
from octopon.core.users.sub.organisation.sub.invite.root import Invite
from octopon.core.users.sub.organisation.sub.invite.summary import InviteSummary
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole


@use_case_args
class FindInvitesArgs(OctoponOrganisationArgs):
    """Find invites args."""


@use_case_result
class FindInvitesResult(UseCaseResultBase):
    """Find invites result."""

    # The newest first.
    invites: list[InviteSummary]


@readonly_use_case(OrganisationRole.OWNER)
class FindInvitesUseCase(
    OctoponTransactionalOrganisationReadOnlyUseCase[FindInvitesArgs, FindInvitesResult]
):
    """Find all the invites to an organisation, whoever made them and whatever became of them."""

    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponOrganisationReadonlyContext,
        args: FindInvitesArgs,
    ) -> FindInvitesResult:
        """Execute the command's action."""
        right_now = self._time_provider.get_current_time()
        invites = await uow.get_for(Invite).find_all_generic(
            parent_ref_id=context.organisation.ref_id, allow_archived=True
        )
        return FindInvitesResult(
            invites=[
                InviteSummary.from_invite(invite, right_now)
                for invite in sorted(
                    invites,
                    key=lambda i: (i.created_time, i.ref_id.as_int()),
                    reverse=True,
                )
            ]
        )
