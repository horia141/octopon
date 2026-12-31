"""Use case for going to Google to sign in."""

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
class StartGoogleSignInArgs(UseCaseArgsBase):
    """Start Google sign in args."""

    # Where Google sends them back to, which it has to know.
    ready_url: SystemUrl
    # Where they go from there.
    callback_success_url: SystemUrl
    callback_failure_url: SystemUrl


@use_case_result
class StartGoogleSignInResult(UseCaseResultBase):
    """Start Google sign in result."""

    authorisation_url: SystemUrl
    # Whoever comes back has to have the same.
    state: str


@secure_class
class StartGoogleSignInUseCase(
    OctoponGuestReadonlyUseCase[StartGoogleSignInArgs, StartGoogleSignInResult]
):
    """Find out which page of Google to go to, to sign in."""

    async def _execute(
        self, context: OctoponGuestReadonlyContext, args: StartGoogleSignInArgs
    ) -> StartGoogleSignInResult:
        """Execute the command."""
        client = self._ports.google_oauth_client_if_on(self._global_properties)
        authorisation_url, state = client.start_sign_in(
            args.ready_url, args.callback_success_url, args.callback_failure_url
        )
        return StartGoogleSignInResult(authorisation_url=authorisation_url, state=state)
