"""Use case for adding a password to an account that has none."""

from jupiter.framework.errors import InputValidationError
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.secure import secure_class
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponTransactionalLoggedInMutationUseCase,
)
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.root import UserRepository
from octopon.core.users.service.load_auth_methods import LoadAuthMethodsService
from octopon.core.users.sub.auth_local.password_new_plain import PasswordNewPlain
from octopon.core.users.sub.auth_local.root import AuthLocal
from octopon.core.users.sub.auth_local.sub.recovery_token.plain import (
    RecoveryTokenPlain,
)
from octopon.core.users.sub.auth_local.sub.recovery_token.root import RecoveryToken


@use_case_args
class AddLocalAuthArgs(UseCaseArgsBase):
    """Add local auth args."""

    new_password: PasswordNewPlain
    new_password_repeat: PasswordNewPlain


@use_case_result
class AddLocalAuthResult(UseCaseResultBase):
    """Add local auth result."""

    new_recovery_token: RecoveryTokenPlain


@secure_class
class AddLocalAuthUseCase(
    OctoponTransactionalLoggedInMutationUseCase[AddLocalAuthArgs, AddLocalAuthResult]
):
    """Let whoever asks also sign in with their address and a password.

    The address is theirs for sure, as nobody can do anything here before it is verified.
    """

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: AddLocalAuthArgs,
    ) -> AddLocalAuthResult:
        """Execute the command's action."""
        user = await uow.get(UserRepository).load_to_change(context.user.ref_id)
        if UserAuthMethod.LOCAL in await LoadAuthMethodsService().do_it(
            uow, user.ref_id
        ):
            raise InputValidationError("You have a password already.")

        auth = await uow.get_for(AuthLocal).create(
            AuthLocal.new_auth(
                context.domain_context,
                user_ref_id=user.ref_id,
                password=args.new_password,
                password_repeat=args.new_password_repeat,
            )
        )
        recovery_token, recovery_token_plain = RecoveryToken.new_recovery_token(
            context.domain_context, auth.ref_id
        )
        await uow.get_for(RecoveryToken).create(recovery_token)

        return AddLocalAuthResult(new_recovery_token=recovery_token_plain)
