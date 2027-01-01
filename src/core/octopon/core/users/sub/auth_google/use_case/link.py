"""Use case for connecting an account at Google to that of whoever asks."""

from jupiter.framework.errors import InputValidationError
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.secure import secure_class
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.common.system_url import SystemUrl
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponLoggedInMutationUseCase,
)
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.root import UserRepository
from octopon.core.users.service.load_auth_methods import LoadAuthMethodsService
from octopon.core.users.sub.auth_google.root import (
    AuthGoogle,
    AuthGoogleNotFoundError,
    AuthGoogleRepository,
)


@use_case_args
class LinkGoogleArgs(UseCaseArgsBase):
    """Link (Google auth) use case arguments."""

    code: OauthCode
    # Where Google sent them back to, which it checks.
    ready_url: SystemUrl


@secure_class
class LinkGoogleUseCase(OctoponLoggedInMutationUseCase[LinkGoogleArgs, None]):
    """Let whoever asks also sign in with the account at Google that they just showed is theirs.

    Its address can be another one than theirs here. Nothing else about them changes.
    """

    async def _perform_mutation(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: LinkGoogleArgs,
    ) -> None:
        """Execute the command's action."""
        client = self._ports.google_oauth_client_if_on(self._global_properties)
        info = await client.get_user_info(args.code, args.ready_url)

        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            user = await uow.get(UserRepository).load_to_change(context.user.ref_id)
            try:
                auth = await uow.get(AuthGoogleRepository).load_by_subject_id(
                    info.subject_id
                )
            except AuthGoogleNotFoundError:
                pass
            else:
                raise InputValidationError(
                    "This Google account is connected already."
                    if auth.user.ref_id == user.ref_id
                    # Also if they closed their account here.
                    else "Somebody else here signs in with this Google account."
                )
            if UserAuthMethod.GOOGLE in await LoadAuthMethodsService().do_it(
                uow, user.ref_id
            ):
                raise InputValidationError(
                    "Another Google account is connected already. Disconnect that one first."
                )
            if info.refresh_token is None:
                raise InputValidationError(
                    "Connecting Google did not work. Please try again."
                )
            await uow.get_for(AuthGoogle).create(
                AuthGoogle.new_auth(
                    context.domain_context,
                    user_ref_id=user.ref_id,
                    subject_id=info.subject_id,
                    refresh_token=info.refresh_token,
                )
            )
