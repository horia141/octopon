"""Use case for going to Apple to sign in."""

from jupiter.framework.secure import secure_class
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.common.system_url import SystemUrl
from octopon.core.config import (
    OctoponGuestReadonlyContext,
    OctoponGuestReadonlyUseCase,
)


@use_case_args
class StartAppleSignInArgs(UseCaseArgsBase):
    """Start Apple sign in args."""

    # Where Apple sends them back to, which it has to know.
    ready_url: SystemUrl
    # Where they go from there.
    callback_success_url: SystemUrl
    callback_failure_url: SystemUrl


@use_case_result
class StartAppleSignInResult(UseCaseResultBase):
    """Start Apple sign in result."""

    authorisation_url: SystemUrl
    # Whoever comes back has to have the same.
    state: str


@secure_class
class StartAppleSignInUseCase(
    OctoponGuestReadonlyUseCase[StartAppleSignInArgs, StartAppleSignInResult]
):
    """Find out which page of Apple to go to, to sign in."""

    async def _execute(
        self, context: OctoponGuestReadonlyContext, args: StartAppleSignInArgs
    ) -> StartAppleSignInResult:
        """Execute the command."""
        client = self._ports.apple_oauth_client_if_on(self._global_properties)
        authorisation_url, state = client.start_sign_in(
            args.ready_url, args.callback_success_url, args.callback_failure_url
        )
        return StartAppleSignInResult(authorisation_url=authorisation_url, state=state)
