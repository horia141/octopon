"""Use case for knowing where somebody goes who comes back from Google."""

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
class CheckGoogleSignInArgs(UseCaseArgsBase):
    """Check Google sign in args."""

    state: str


@use_case_result
class CheckGoogleSignInResult(UseCaseResultBase):
    """Check Google sign in result."""

    callback_success_url: SystemUrl
    callback_failure_url: SystemUrl


@secure_class
class CheckGoogleSignInUseCase(
    OctoponGuestReadonlyUseCase[CheckGoogleSignInArgs, CheckGoogleSignInResult]
):
    """Find out where somebody goes who comes back from Google.

    Their code goes there too. So it fails if the state is not one that we gave.
    """

    async def _execute(
        self, context: OctoponGuestReadonlyContext, args: CheckGoogleSignInArgs
    ) -> CheckGoogleSignInResult:
        """Execute the command."""
        client = self._ports.google_oauth_client_if_on(self._global_properties)
        state = client.check_state(args.state)
        return CheckGoogleSignInResult(
            callback_success_url=state.callback_success_url,
            callback_failure_url=state.callback_failure_url,
        )
