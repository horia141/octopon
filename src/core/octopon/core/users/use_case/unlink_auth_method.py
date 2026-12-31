"""Use case for taking off a way to sign in."""

from jupiter.framework.context import DomainContext
from jupiter.framework.errors import InputValidationError
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.secure import secure_class
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.backend_blend import OctoponAuthProvider
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponLoggedInMutationUseCase,
)
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.oauth.refresh_token_encrypted import OauthRefreshTokenEncrypted
from octopon.core.users.root import User, UserRepository
from octopon.core.users.service.load_auth_methods import LoadAuthMethodsService
from octopon.core.users.service.revoke_apple import RevokeAppleService
from octopon.core.users.sub.auth_apple.root import AuthApple
from octopon.core.users.sub.auth_google.root import AuthGoogle
from octopon.core.users.sub.auth_local.root import AuthLocal
from octopon.core.users.sub.auth_local.sub.recovery_token.root import RecoveryToken


@use_case_args
class UnlinkAuthMethodArgs(UseCaseArgsBase):
    """Unlink auth method args."""

    auth_method: UserAuthMethod


@secure_class
class UnlinkAuthMethodUseCase(
    OctoponLoggedInMutationUseCase[UnlinkAuthMethodArgs, None]
):
    """Take off a way that whoever asks signs in with, except for the last one.

    An account at Google or Apple is free for another user then.
    """

    async def _perform_mutation(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: UnlinkAuthMethodArgs,
    ) -> None:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            # Two at the same moment could leave them with none.
            user = await uow.get(UserRepository).load_to_change(context.user.ref_id)
            await self._check(uow, user, args.auth_method)
            to_revoke = await self._remove(
                context.domain_context, uow, user, args.auth_method
            )

        # Once it is off for sure. If Apple does not take it, it stays off.
        if to_revoke is not None:
            await RevokeAppleService(self._ports).revoke(user.ref_id, to_revoke)

    async def _check(
        self, uow: DomainUnitOfWork, user: User, auth_method: UserAuthMethod
    ) -> None:
        """Fail if they do not have it, or could not sign in without it."""
        methods = await LoadAuthMethodsService().do_it(uow, user.ref_id)
        if auth_method not in methods:
            raise InputValidationError("You do not sign in with that.")

        has_google_apple = (
            self._global_properties.auth_provider
            == OctoponAuthProvider.LOCAL_GOOGLE_APPLE
        )
        if not any(
            it != auth_method and (it == UserAuthMethod.LOCAL or has_google_apple)
            for it in methods
        ):
            raise InputValidationError(
                "This is the only way that you can sign in. Add another one first."
            )

    async def _remove(
        self,
        ctx: DomainContext,
        uow: DomainUnitOfWork,
        user: User,
        auth_method: UserAuthMethod,
    ) -> OauthRefreshTokenEncrypted | None:
        """Remove it. Gives what is to be revoked at Apple, if anything."""
        if auth_method == UserAuthMethod.APPLE:
            apple = await uow.get_for(AuthApple).remove_by_parent(ctx, user.ref_id)
            return apple.refresh_token
        if auth_method == UserAuthMethod.GOOGLE:
            await uow.get_for(AuthGoogle).remove_by_parent(ctx, user.ref_id)
            return None
        auth = await uow.get_for(AuthLocal).load_by_parent(user.ref_id)
        await uow.get_for(RecoveryToken).remove_by_parent(ctx, auth.ref_id)
        await uow.get_for(AuthLocal).remove_by_parent(ctx, user.ref_id)
        return None
