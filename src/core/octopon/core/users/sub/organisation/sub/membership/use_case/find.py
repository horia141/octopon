"""Use case for finding who is in an organisation."""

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
from octopon.core.users.sub.organisation.sub.membership.root import Membership
from octopon.core.users.sub.organisation.sub.membership.summary import MemberSummary


@use_case_args
class FindMembersArgs(OctoponOrganisationArgs):
    """Find members args."""


@use_case_result
class FindMembersResult(UseCaseResultBase):
    """Find members result."""

    # By name.
    members: list[MemberSummary]


class FindMembersUseCase(
    OctoponTransactionalOrganisationReadOnlyUseCase[FindMembersArgs, FindMembersResult]
):
    """Find who is in an organisation, and with which role."""

    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponOrganisationReadonlyContext,
        args: FindMembersArgs,
    ) -> FindMembersResult:
        """Execute the command's action."""
        memberships = await uow.get_for(Membership).find_all_generic(
            parent_ref_id=context.organisation.ref_id
        )
        users = await uow.get_for(User).find_all(
            filter_ref_ids=[membership.user_ref_id for membership in memberships]
        )
        membership_of = {it.user_ref_id: it for it in memberships}
        return FindMembersResult(
            members=[
                MemberSummary.from_membership(membership_of[user.ref_id], user)
                for user in sorted(
                    users,
                    # Two can have the same name.
                    key=lambda u: (str(u.name).casefold(), u.ref_id.as_int()),
                )
            ]
        )
