"""Use case for removing another user from the instance."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case import mutation_use_case
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.archival_reason import OctoponArchivalReason
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponTransactionalLoggedInMutationUseCase,
)
from octopon.core.users.role import UserRole
from octopon.core.users.service.close_user_account import CloseUserAccountService
from octopon.core.users.service.revoke_apple import RevokeAppleService


@use_case_args
class AdminRemoveUserArgs(UseCaseArgsBase):
    """Admin remove user args."""

    ref_id: EntityId


@mutation_use_case(UserRole.ADMIN)
class AdminRemoveUserUseCase(
    OctoponTransactionalLoggedInMutationUseCase[AdminRemoveUserArgs, None]
):
    """Remove another user from the instance.

    This closes their account, as if they had done it themselves. Only being the last
    owner of an organisation does not stop it: another member becomes the owner.
    """

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: AdminRemoveUserArgs,
    ) -> None:
        """Execute the command's action."""
        await CloseUserAccountService().do_it(
            context.domain_context, uow, args.ref_id, OctoponArchivalReason.ADMIN
        )

    async def _perform_post_transactional_mutation_work(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: AdminRemoveUserArgs,
        results: None,
    ) -> None:
        """Give back what we have from Apple, once the account is closed for sure."""
        await RevokeAppleService(self._ports).do_it(context.domain_context, args.ref_id)
