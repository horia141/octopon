"""Use case for looking at a user of the instance."""

from jupiter.framework.base.entity_id import EntityId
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
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.role import UserRole
from octopon.core.users.root import User
from octopon.core.users.service.load_auth_methods import LoadAuthMethodsService
from octopon.core.users.sub.admin.user_summary import AdminUserSummary
from octopon.core.users.sub.organisation.sub.membership.root import Membership


@use_case_args
class AdminLoadUserArgs(UseCaseArgsBase):
    """Admin load user args."""

    ref_id: EntityId


@use_case_result
class AdminLoadUserResult(UseCaseResultBase):
    """Admin load user result."""

    user: AdminUserSummary
    auth_methods: list[UserAuthMethod]


@readonly_use_case(UserRole.ADMIN)
class AdminLoadUserUseCase(
    OctoponTransactionalLoggedInReadOnlyUseCase[AdminLoadUserArgs, AdminLoadUserResult]
):
    """Look at a user of the instance."""

    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponLoggedInReadonlyContext,
        args: AdminLoadUserArgs,
    ) -> AdminLoadUserResult:
        """Execute the command's action."""
        # Somebody with a closed account is not found, like a user that never was.
        user = await uow.get_for(User).load_by_id(args.ref_id)
        memberships = await uow.get_for(Membership).find_all_generic(
            user_ref_id=[user.ref_id]
        )
        return AdminLoadUserResult(
            user=AdminUserSummary.from_user(user, len(memberships)),
            auth_methods=await LoadAuthMethodsService().do_it(uow, user.ref_id),
        )
