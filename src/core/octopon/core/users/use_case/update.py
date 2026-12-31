"""Use case for changing what is known about whoever asks."""

from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.update_action import UpdateAction
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.common.timezone import Timezone
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponTransactionalLoggedInMutationUseCase,
)
from octopon.core.users.name import UserName
from octopon.core.users.root import User, UserRepository


@use_case_args
class UpdateUserArgs(UseCaseArgsBase):
    """Update user args."""

    name: UpdateAction[UserName]
    timezone: UpdateAction[Timezone]


class UpdateUserUseCase(
    OctoponTransactionalLoggedInMutationUseCase[UpdateUserArgs, None]
):
    """Change the name or the timezone of whoever asks."""

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: UpdateUserArgs,
    ) -> None:
        """Execute the command's action."""
        user = await uow.get(UserRepository).load_to_change(context.user.ref_id)
        await uow.get_for(User).save(
            user.update(context.domain_context, name=args.name, timezone=args.timezone)
        )
