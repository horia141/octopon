"""Use case for connecting an account at Apple to that of whoever asks."""

from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.secure import secure_class
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.common.system_url import SystemUrl
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponLoggedInMutationUseCase,
)
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.service.link_apple import LinkAppleService


@use_case_args
class LinkAppleArgs(UseCaseArgsBase):
    """Link (Apple auth) use case arguments."""

    code: OauthCode
    # Where Apple sent them back to, which it checks.
    ready_url: SystemUrl


@secure_class
class LinkAppleUseCase(OctoponLoggedInMutationUseCase[LinkAppleArgs, None]):
    """Let whoever asks also sign in with the account at Apple that they just showed is theirs.

    Its address can be another one than theirs here. Nothing else about them changes.
    """

    async def _perform_mutation(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: LinkAppleArgs,
    ) -> None:
        """Execute the command's action."""
        client = self._ports.apple_oauth_client_if_on(self._global_properties)
        info = await client.get_user_info(args.code, args.ready_url, user_json=None)

        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            await LinkAppleService().do_it(
                context.domain_context, uow, context.user.ref_id, info
            )
