"""Use case for signing up or in with Apple."""

from jupiter.framework.auth.auth_token_ext import AuthTokenExt
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.secure import secure_class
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
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.root import User
from octopon.core.users.service.login_apple import LoginAppleService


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
        user, is_new = await LoginAppleService(
            self._ports, self._global_properties, self._time_provider
        ).do_it(context.domain_context, info, args.user_timezone)

        auth_token = self._auth_token_stamper.stamp_for_general_long(user.ref_id)

        return InitCreateUserOrLoginAppleResult(
            user=user, is_new=is_new, auth_token_ext=auth_token.to_ext()
        )
