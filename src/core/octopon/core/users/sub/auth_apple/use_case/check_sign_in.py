"""Use case for knowing where somebody goes who comes back from Apple."""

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
class CheckAppleSignInArgs(UseCaseArgsBase):
    """Check Apple sign in args."""

    state: str


@use_case_result
class CheckAppleSignInResult(UseCaseResultBase):
    """Check Apple sign in result."""

    callback_success_url: SystemUrl
    callback_failure_url: SystemUrl


@secure_class
class CheckAppleSignInUseCase(
    OctoponGuestReadonlyUseCase[CheckAppleSignInArgs, CheckAppleSignInResult]
):
    """Find out where somebody goes who comes back from Apple.

    Their code goes there too. So it fails if the state is not one that we gave.
    """

    async def _execute(
        self, context: OctoponGuestReadonlyContext, args: CheckAppleSignInArgs
    ) -> CheckAppleSignInResult:
        """Execute the command."""
        client = self._ports.apple_oauth_client_if_on(self._global_properties)
        state = client.check_state(args.state)
        return CheckAppleSignInResult(
            callback_success_url=state.callback_success_url,
            callback_failure_url=state.callback_failure_url,
        )
