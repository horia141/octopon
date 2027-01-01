"""Use case for signing in with an email address and a password."""

import asyncio

from jupiter.framework.auth.auth_token_ext import AuthTokenExt
from jupiter.framework.secure import secure_class
from jupiter.framework.storage.repository import EntityNotFoundError
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.common.email_address import EmailAddress
from octopon.core.config import (
    OctoponGuestReadonlyContext,
    OctoponGuestReadonlyUseCase,
)
from octopon.core.users.root import UserRepository
from octopon.core.users.sub.auth_local.password_plain import PasswordPlain
from octopon.core.users.sub.auth_local.root import AuthLocal


class InvalidLoginCredentialsError(Exception):
    """Error raised when either an email address or password are not good."""


@use_case_args
class LoginLocalArgs(UseCaseArgsBase):
    """Login (local auth) arguments."""

    email_address: EmailAddress
    password: PasswordPlain


@use_case_result
class LoginLocalResult(UseCaseResultBase):
    """Login (local auth) result."""

    auth_token_ext: AuthTokenExt


@secure_class
class LoginLocalUseCase(OctoponGuestReadonlyUseCase[LoginLocalArgs, LoginLocalResult]):
    """Sign somebody in with their email address and password."""

    async def _execute(
        self,
        context: OctoponGuestReadonlyContext,
        args: LoginLocalArgs,
    ) -> LoginLocalResult:
        """Execute the command."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            try:
                user = await uow.get(UserRepository).load_by_email_address(
                    args.email_address
                )
                auth = await uow.get_for(AuthLocal).load_by_parent(user.ref_id)
            except EntityNotFoundError as err:
                # Also if they only sign in with Google or Apple. That is not for just anybody to know.
                raise InvalidLoginCredentialsError(
                    "User email or password invalid"
                ) from err

        if not await asyncio.to_thread(auth.check_password_against, args.password):
            raise InvalidLoginCredentialsError("User email or password invalid")

        auth_token = self._auth_token_stamper.stamp_for_general_long(user.ref_id)

        return LoginLocalResult(auth_token_ext=auth_token.to_ext())
