"""Use case for loading a member of an organisation."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.storage.repository import DomainUnitOfWork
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
from octopon.core.users.root import User
from octopon.core.users.sub.organisation.service.keep_an_owner import KeepAnOwnerService
from octopon.core.users.sub.organisation.sub.membership.root import Membership
from octopon.core.users.sub.organisation.sub.membership.summary import MemberSummary


@use_case_args
class LoadMemberArgs(OctoponOrganisationArgs):
    """Load member args."""

    ref_id: EntityId


@use_case_result
class LoadMemberResult(UseCaseResultBase):
    """Load member result."""

    member: MemberSummary
    # Who is cannot leave, be removed or become a member.
    is_only_owner: bool


class LoadMemberUseCase(
    OctoponTransactionalOrganisationReadOnlyUseCase[LoadMemberArgs, LoadMemberResult]
):
    """Load a member of an organisation."""

    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponOrganisationReadonlyContext,
        args: LoadMemberArgs,
    ) -> LoadMemberResult:
        """Execute the command's action."""
        membership = await self._load_in_organisation(uow, Membership, args.ref_id)
        user = await uow.get_for(User).load_by_id(membership.user_ref_id)
        return LoadMemberResult(
            member=MemberSummary.from_membership(membership, user),
            is_only_owner=await KeepAnOwnerService().is_only_owner(uow, membership),
        )
