"""Use case for changing a password."""

from jupiter.framework.errors import InputValidationError
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.secure import secure_class
from jupiter.framework.storage.repository import DomainUnitOfWork, EntityNotFoundError
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponTransactionalLoggedInMutationUseCase,
)
from octopon.core.users.sub.auth_local.password_new_plain import PasswordNewPlain
from octopon.core.users.sub.auth_local.password_plain import PasswordPlain
from octopon.core.users.sub.auth_local.root import AuthLocal, IncorrectPasswordError


class InvalidChangePasswordCredentialsError(Exception):
    """Error raised when the current password is not good."""


@use_case_args
class ChangePasswordArgs(UseCaseArgsBase):
    """Change password args."""

    current_password: PasswordPlain
    new_password: PasswordNewPlain
    new_password_repeat: PasswordNewPlain


@secure_class
class ChangePasswordUseCase(
    OctoponTransactionalLoggedInMutationUseCase[ChangePasswordArgs, None]
):
    """Change the password of whoever asks, who has to know the one they have.

    Their recovery token stays the same.
    """

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: ChangePasswordArgs,
    ) -> None:
        """Execute the command's action."""
        try:
            auth = await uow.get_for(AuthLocal).load_by_parent(context.user.ref_id)
        except EntityNotFoundError as err:
            raise InputValidationError("You have no password to change.") from err

        try:
            auth = auth.change_password(
                context.domain_context,
                current_password=args.current_password,
                new_password=args.new_password,
                new_password_repeat=args.new_password_repeat,
            )
        except IncorrectPasswordError as err:
            raise InvalidChangePasswordCredentialsError("Invalid password") from err
        await uow.get_for(AuthLocal).save(auth)
