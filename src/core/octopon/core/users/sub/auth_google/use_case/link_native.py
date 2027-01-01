"""Use case for connecting an account at Google to that of whoever asks, through the phone."""

from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.secure import secure_class
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponLoggedInMutationUseCase,
)
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.service.link_google import LinkGoogleService


@use_case_args
class LinkGoogleNativeArgs(UseCaseArgsBase):
    """Link (Google auth, native) use case arguments."""

    code: OauthCode


@secure_class
class LinkGoogleNativeUseCase(
    OctoponLoggedInMutationUseCase[LinkGoogleNativeArgs, None]
):
    """Let whoever asks also sign in with the account at Google that their phone has.

    They never left the mobile app, so unlike in a browser there is no address that they came back
    to.
    """

    async def _perform_mutation(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: LinkGoogleNativeArgs,
    ) -> None:
        """Execute the command's action."""
        client = self._ports.google_oauth_client_if_on(self._global_properties)
        info = await client.get_user_info_from_native_code(args.code)

        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            await LinkGoogleService().do_it(
                context.domain_context, uow, context.user.ref_id, info
            )
