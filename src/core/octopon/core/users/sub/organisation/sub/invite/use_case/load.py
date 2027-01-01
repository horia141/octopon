"""Use case for loading an invite to an organisation."""

from jupiter.framework.base.entity_id import EntityId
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
class LoadInviteArgs(OctoponOrganisationArgs):
    """Load invite args."""

    ref_id: EntityId


@use_case_result
class LoadInviteResult(UseCaseResultBase):
    """Load invite result."""

    invite: InviteSummary


@readonly_use_case(OrganisationRole.OWNER)
class LoadInviteUseCase(
    OctoponTransactionalOrganisationReadOnlyUseCase[LoadInviteArgs, LoadInviteResult]
):
    """Load an invite to an organisation, for its owners. Whoever got it opens it instead."""

    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponOrganisationReadonlyContext,
        args: LoadInviteArgs,
    ) -> LoadInviteResult:
        """Execute the command's action."""
        invite = await self._load_in_organisation(uow, Invite, args.ref_id)
        return LoadInviteResult(
            invite=InviteSummary.from_invite(
                invite, self._time_provider.get_current_time()
            )
        )
