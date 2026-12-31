"""Use case for looking at the account of whoever asks."""

from jupiter.framework.storage.repository import DomainUnitOfWork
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
from octopon.core.users.root import User
from octopon.core.users.service.close_user_account import CloseUserAccountService
from octopon.core.users.service.load_auth_methods import LoadAuthMethodsService
from octopon.core.users.sub.organisation.root import Organisation


@use_case_args
class LoadUserArgs(UseCaseArgsBase):
    """Load user args."""


@use_case_result
class LoadUserResult(UseCaseResultBase):
    """Load user result."""

    user: User
    auth_methods: list[UserAuthMethod]
    # Those that go if they close their account, as nobody else is there.
    organisations_that_go: list[Organisation]
    # Those that would have no owner. While there are any, it cannot be closed.
    organisations_without_owner: list[Organisation]


class LoadUserUseCase(
    OctoponTransactionalLoggedInReadOnlyUseCase[LoadUserArgs, LoadUserResult]
):
    """Look at the account of whoever asks, and at what closing it would do."""

    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponLoggedInReadonlyContext,
        args: LoadUserArgs,
    ) -> LoadUserResult:
        """Execute the command's action."""
        that_go, without_owner = await CloseUserAccountService().look_ahead(
            uow, context.user
        )
        return LoadUserResult(
            user=context.user,
            auth_methods=await LoadAuthMethodsService().do_it(uow, context.user.ref_id),
            organisations_that_go=that_go,
            organisations_without_owner=without_owner,
        )
