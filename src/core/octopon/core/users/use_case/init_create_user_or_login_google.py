"""Use case for signing up or in with Google."""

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
from octopon.core.users.service.login_google import LoginGoogleService


@use_case_args
class InitCreateUserOrLoginGoogleArgs(UseCaseArgsBase):
    """Init create user or login (Google auth) use case arguments."""

    code: OauthCode
    # Where Google sent them back to, which it checks.
    ready_url: SystemUrl
    # Google does not know it. Only for somebody new.
    user_timezone: Timezone


@use_case_result
class InitCreateUserOrLoginGoogleResult(UseCaseResultBase):
    """Init create user or login (Google auth) use case result."""

    user: User
    is_new: bool
    auth_token_ext: AuthTokenExt


@secure_class
class InitCreateUserOrLoginGoogleUseCase(
    OctoponGuestMutationUseCase[
        InitCreateUserOrLoginGoogleArgs, InitCreateUserOrLoginGoogleResult
    ]
):
    """Sign somebody in who said yes at Google, and up if it is their first time.

    Only what Google calls them says which user they are. An account with the same address is
    left alone.
    """

    async def _execute(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponGuestMutationContext,
        args: InitCreateUserOrLoginGoogleArgs,
    ) -> InitCreateUserOrLoginGoogleResult:
        """Execute the command's action."""
        client = self._ports.google_oauth_client_if_on(self._global_properties)
        info = await client.get_user_info(args.code, args.ready_url)
        user, is_new = await LoginGoogleService(
            self._ports, self._global_properties, self._time_provider
        ).do_it(context.domain_context, info, args.user_timezone)

        auth_token = self._auth_token_stamper.stamp_for_general_long(user.ref_id)

        return InitCreateUserOrLoginGoogleResult(
            user=user, is_new=is_new, auth_token_ext=auth_token.to_ext()
        )
