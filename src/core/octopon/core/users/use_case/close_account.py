"""Use case for closing the account of whoever asks."""

from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.secure import secure_class
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.archival_reason import OctoponArchivalReason
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponTransactionalLoggedInMutationUseCase,
)
from octopon.core.users.service.close_user_account import CloseUserAccountService
from octopon.core.users.service.revoke_apple import RevokeAppleService


@use_case_args
class CloseAccountArgs(UseCaseArgsBase):
    """Close account args."""


@secure_class
class CloseAccountUseCase(
    OctoponTransactionalLoggedInMutationUseCase[CloseAccountArgs, None]
):
    """Close the account of whoever asks, with the organisations where nobody else is.

    There is no way back, and nobody can sign up with the address again. An admin
    cannot do it.
    """

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: CloseAccountArgs,
    ) -> None:
        """Execute the command's action."""
        await CloseUserAccountService().do_it(
            context.domain_context,
            uow,
            context.user.ref_id,
            OctoponArchivalReason.USER,
        )

    async def _perform_post_transactional_mutation_work(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: CloseAccountArgs,
        results: None,
    ) -> None:
        """Give back what we have from Apple, once the account is closed for sure."""
        await RevokeAppleService(self._ports).do_it(
            context.domain_context, context.user.ref_id
        )
