"""Use case for signing up or in with Apple, through the phone."""

from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.secure import secure_class
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.common.timezone import Timezone
from octopon.core.config import (
    OctoponGuestMutationContext,
    OctoponGuestMutationUseCase,
)
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.service.login_apple import LoginAppleService
from octopon.core.users.use_case.init_create_user_or_login_apple import (
    InitCreateUserOrLoginAppleResult,
)


@use_case_args
class InitCreateUserOrLoginAppleNativeArgs(UseCaseArgsBase):
    """Init create user or login (Apple auth, native) use case arguments."""

    code: OauthCode
    # Apple does not know it. Only for somebody new.
    user_timezone: Timezone
    # What the phone says next to the code, and only the first time: their name.
    apple_user_json: str | None


@secure_class
class InitCreateUserOrLoginAppleNativeUseCase(
    OctoponGuestMutationUseCase[
        InitCreateUserOrLoginAppleNativeArgs, InitCreateUserOrLoginAppleResult
    ]
):
    """Sign somebody in who said yes to Apple on their phone, and up if it is their first time.

    They never left the mobile app, so unlike in a browser there is no address that they came back
    to.
    """

    async def _execute(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponGuestMutationContext,
        args: InitCreateUserOrLoginAppleNativeArgs,
    ) -> InitCreateUserOrLoginAppleResult:
        """Execute the command's action."""
        client = self._ports.apple_oauth_client_if_on(self._global_properties)
        info = await client.get_user_info_from_native_code(
            args.code, args.apple_user_json
        )
        user, is_new = await LoginAppleService(
            self._ports, self._global_properties, self._time_provider
        ).do_it(context.domain_context, info, args.user_timezone)

        auth_token = self._auth_token_stamper.stamp_for_general_long(user.ref_id)

        return InitCreateUserOrLoginAppleResult(
            user=user, is_new=is_new, auth_token_ext=auth_token.to_ext()
        )
