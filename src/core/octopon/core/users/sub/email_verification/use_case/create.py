"""Use case for creating an email verification attempt."""

from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.secure import secure_class
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.config import (
    OctoponGuestMutationContext,
    OctoponGuestMutationUseCase,
)
from octopon.core.users.service.load_session_user import LoadSessionUserService
from octopon.core.users.sub.email_verification.service.create_email_verification_attempt import (
    CreateEmailVerificationAttemptService,
)


@use_case_args
class CreateEmailVerificationAttemptArgs(UseCaseArgsBase):
    """Create email verification attempt args.

    It is for the user signed in, who has just signed up.
    """


@secure_class
class CreateEmailVerificationAttemptUseCase(
    OctoponGuestMutationUseCase[CreateEmailVerificationAttemptArgs, None]
):
    """Use case for creating an email verification attempt."""

    async def _execute(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponGuestMutationContext,
        args: CreateEmailVerificationAttemptArgs,
    ) -> None:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            user = await LoadSessionUserService().do_it(uow, context)
        await CreateEmailVerificationAttemptService(
            self._ports.domain_storage_engine,
            self._ports.email_sender,
            self._global_properties.env,
        ).do_it(
            ctx=context.domain_context,
            right_now=self._time_provider.get_current_time(),
            user_id=user.ref_id,
        )
