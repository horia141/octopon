"""Use case for making another user an admin."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case import mutation_use_case
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponTransactionalLoggedInMutationUseCase,
)
from octopon.core.users.role import UserRole
from octopon.core.users.root import User, UserRepository


@use_case_args
class PromoteToAdminArgs(UseCaseArgsBase):
    """Promote to admin args."""

    ref_id: EntityId


@mutation_use_case(UserRole.ADMIN)
class PromoteToAdminUseCase(
    OctoponTransactionalLoggedInMutationUseCase[PromoteToAdminArgs, None]
):
    """Make another user an admin.

    There is no way back: an admin can be neither removed nor demoted, and cannot
    close their account.
    """

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: PromoteToAdminArgs,
    ) -> None:
        """Execute the command's action."""
        # Somebody with a closed account is not found, like a user that never was.
        user = await uow.get(UserRepository).load_to_change(args.ref_id)
        if user.role == UserRole.ADMIN:
            raise InputValidationError(f"{user.name} is an admin already.")

        await uow.get_for(User).save(user.promote_to_admin(context.domain_context))
