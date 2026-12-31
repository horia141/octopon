"""Use case for signing up with an email address and a password."""

import logging

from jupiter.framework.auth.auth_token_ext import AuthTokenExt
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.secure import secure_class
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.backend_blend import OctoponEmailVerificationStrategy
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.timezone import Timezone
from octopon.core.config import (
    OctoponGuestMutationContext,
    OctoponGuestMutationUseCase,
)
from octopon.core.users.name import UserName
from octopon.core.users.root import User
from octopon.core.users.sub.auth_local.password_new_plain import PasswordNewPlain
from octopon.core.users.sub.auth_local.root import AuthLocal
from octopon.core.users.sub.auth_local.sub.recovery_token.plain import (
    RecoveryTokenPlain,
)
from octopon.core.users.sub.auth_local.sub.recovery_token.root import RecoveryToken
from octopon.core.users.sub.email_verification.email_sender import EmailSendError
from octopon.core.users.sub.email_verification.service.create_email_verification_attempt import (
    CreateEmailVerificationAttemptService,
)

LOGGER = logging.getLogger(__name__)


@use_case_args
class InitCreateUserLocalArgs(UseCaseArgsBase):
    """Init create user (local auth) use case arguments."""

    user_email_address: EmailAddress
    user_name: UserName
    user_timezone: Timezone
    auth_password: PasswordNewPlain
    auth_password_repeat: PasswordNewPlain


@use_case_result
class InitCreateUserLocalResult(UseCaseResultBase):
    """Init create user (local auth) use case result."""

    new_user: User
    auth_token_ext: AuthTokenExt
    # Only here, as only its hash is kept.
    recovery_token: RecoveryTokenPlain


@secure_class
class InitCreateUserLocalUseCase(
    OctoponGuestMutationUseCase[InitCreateUserLocalArgs, InitCreateUserLocalResult]
):
    """Sign somebody up with an email address and a password.

    They are signed in from then on, and are in no organisation. Where the
    instance verifies email addresses, they get a code to enter first.
    """

    async def _execute(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponGuestMutationContext,
        args: InitCreateUserLocalArgs,
    ) -> InitCreateUserLocalResult:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            new_user = await uow.get_for(User).create(
                User.new_user(
                    context.domain_context,
                    email_address=args.user_email_address,
                    name=args.user_name,
                    timezone=args.user_timezone,
                    verified=(
                        self._global_properties.email_verification_strategy
                        == OctoponEmailVerificationStrategy.NONE
                    ),
                )
            )
            new_auth = await uow.get_for(AuthLocal).create(
                AuthLocal.new_auth(
                    context.domain_context,
                    user_ref_id=new_user.ref_id,
                    password=args.auth_password,
                    password_repeat=args.auth_password_repeat,
                )
            )
            new_recovery_token, recovery_token = RecoveryToken.new_recovery_token(
                context.domain_context, auth_local_ref_id=new_auth.ref_id
            )
            await uow.get_for(RecoveryToken).create(new_recovery_token)

        if not new_user.verified:
            try:
                await CreateEmailVerificationAttemptService(
                    self._ports.domain_storage_engine,
                    self._ports.email_sender,
                    self._global_properties.env,
                ).do_it(
                    ctx=context.domain_context,
                    right_now=self._time_provider.get_current_time(),
                    user_id=new_user.ref_id,
                )
            except EmailSendError:
                # They have an account by now, and see the recovery token only here. They can
                # ask for another code.
                LOGGER.exception("Could not send the code of a new user")

        auth_token = self._auth_token_stamper.stamp_for_general_long(new_user.ref_id)

        return InitCreateUserLocalResult(
            new_user=new_user,
            auth_token_ext=auth_token.to_ext(),
            recovery_token=recovery_token,
        )
