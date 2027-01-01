"""Use case for signing up or in with Apple."""

from jupiter.framework.auth.auth_token_ext import AuthTokenExt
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
from octopon.core.common.system_url import SystemUrl
from octopon.core.common.timezone import Timezone
from octopon.core.config import (
    OctoponGuestMutationContext,
    OctoponGuestMutationUseCase,
)
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.root import User, UserAlreadyExistsButIsArchivedError
from octopon.core.users.service.sign_up import SignUpService
from octopon.core.users.sub.auth_apple.root import (
    AuthApple,
    AuthAppleNotFoundError,
    AuthAppleRepository,
)
from octopon.core.users.sub.auth_apple.user_info import AppleUserInfo


@use_case_args
class InitCreateUserOrLoginAppleArgs(UseCaseArgsBase):
    """Init create user or login (Apple auth) use case arguments."""

    code: OauthCode
    # Where Apple sent them back to, which it checks.
    ready_url: SystemUrl
    # Apple does not know it. Only for somebody new.
    user_timezone: Timezone
    # What Apple says next to the code, and only the first time: their name.
    apple_user_json: str | None


@use_case_result
class InitCreateUserOrLoginAppleResult(UseCaseResultBase):
    """Init create user or login (Apple auth) use case result."""

    user: User
    is_new: bool
    auth_token_ext: AuthTokenExt


@secure_class
class InitCreateUserOrLoginAppleUseCase(
    OctoponGuestMutationUseCase[
        InitCreateUserOrLoginAppleArgs, InitCreateUserOrLoginAppleResult
    ]
):
    """Sign somebody in who said yes at Apple, and up if it is their first time.

    Only what Apple calls them says which user they are. An account with the same address is
    left alone.
    """

    async def _execute(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponGuestMutationContext,
        args: InitCreateUserOrLoginAppleArgs,
    ) -> InitCreateUserOrLoginAppleResult:
        """Execute the command's action."""
        client = self._ports.apple_oauth_client_if_on(self._global_properties)
        info = await client.get_user_info(
            args.code, args.ready_url, args.apple_user_json
        )
        sign_up = SignUpService(self._ports, self._global_properties)

        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            user = await self._sign_in(uow, context, info)
            is_new = user is None
            if user is None:
                if info.refresh_token is None:
                    raise InputValidationError(
                        "Signing up with Apple did not work. Please try again."
                    )
                user = await sign_up.create(
                    context.domain_context,
                    uow,
                    email_address=info.email_address,
                    name=info.name,
                    timezone=args.user_timezone,
                    method=UserAuthMethod.APPLE,
                    is_theirs=info.verified,
                )
                await uow.get_for(AuthApple).create(
                    AuthApple.new_auth(
                        context.domain_context,
                        user_ref_id=user.ref_id,
                        subject_id=info.subject_id,
                        refresh_token=info.refresh_token,
                    )
                )

        if is_new:
            await sign_up.send_code(context.domain_context, self._time_provider, user)

        auth_token = self._auth_token_stamper.stamp_for_general_long(user.ref_id)

        return InitCreateUserOrLoginAppleResult(
            user=user, is_new=is_new, auth_token_ext=auth_token.to_ext()
        )

    async def _sign_in(
        self,
        uow: DomainUnitOfWork,
        context: OctoponGuestMutationContext,
        info: AppleUserInfo,
    ) -> User | None:
        """The user that they are, or none if this is their first time."""
        try:
            auth = await uow.get(AuthAppleRepository).load_by_subject_id(
                info.subject_id
            )
        except AuthAppleNotFoundError:
            return None
        user = await uow.get_for(User).load_by_id(auth.user.ref_id, allow_archived=True)
        if user.archived:
            raise UserAlreadyExistsButIsArchivedError(
                f"The account of user {user.ref_id} was closed"
            )
        if info.refresh_token is not None:
            await uow.get_for(AuthApple).save(
                auth.renew(context.domain_context, info.refresh_token)
            )
        return user
