"""Use case for connecting an account at Apple to that of whoever asks, through the phone."""

from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.secure import secure_class
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponLoggedInMutationUseCase,
)
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.service.link_apple import LinkAppleService


@use_case_args
class LinkAppleNativeArgs(UseCaseArgsBase):
    """Link (Apple auth, native) use case arguments."""

    code: OauthCode


@secure_class
class LinkAppleNativeUseCase(OctoponLoggedInMutationUseCase[LinkAppleNativeArgs, None]):
    """Let whoever asks also sign in with the account at Apple that their phone has.

    They never left the mobile app, so unlike in a browser there is no address that they came back
    to.
    """

    async def _perform_mutation(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: LinkAppleNativeArgs,
    ) -> None:
        """Execute the command's action."""
        client = self._ports.apple_oauth_client_if_on(self._global_properties)
        info = await client.get_user_info_from_native_code(args.code, user_json=None)

        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            await LinkAppleService().do_it(
                context.domain_context, uow, context.user.ref_id, info
            )
