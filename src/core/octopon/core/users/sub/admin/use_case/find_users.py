"""Use case for finding the users of the instance."""

from collections import Counter

from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case import readonly_use_case
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.config import (
    OctoponLoggedInReadonlyContext,
    OctoponTransactionalLoggedInReadOnlyUseCase,
)
from octopon.core.users.role import UserRole
from octopon.core.users.root import User
from octopon.core.users.sub.admin.user_summary import AdminUserSummary
from octopon.core.users.sub.organisation.sub.membership.root import Membership


@use_case_args
class AdminFindUsersArgs(UseCaseArgsBase):
    """Admin find users args."""


@use_case_result
class AdminFindUsersResult(UseCaseResultBase):
    """Admin find users result."""

    users: list[AdminUserSummary]


@readonly_use_case(UserRole.ADMIN)
class AdminFindUsersUseCase(
    OctoponTransactionalLoggedInReadOnlyUseCase[
        AdminFindUsersArgs, AdminFindUsersResult
    ]
):
    """Find the users of the instance, by name. Those with a closed account are not there."""

    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponLoggedInReadonlyContext,
        args: AdminFindUsersArgs,
    ) -> AdminFindUsersResult:
        """Execute the command's action."""
        users = await uow.get_for(User).find_all()
        organisation_counts = Counter(
            it.user_ref_id for it in await uow.get_for(Membership).find_all_generic()
        )
        return AdminFindUsersResult(
            users=[
                AdminUserSummary.from_user(user, organisation_counts[user.ref_id])
                for user in sorted(users, key=lambda user: str(user.name).lower())
            ]
        )
