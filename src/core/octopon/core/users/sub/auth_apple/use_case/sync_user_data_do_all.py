"""Use case for checking that Apple still knows those who sign in with it."""

import logging

from jupiter.framework.context import DomainContext
from jupiter.framework.use_case import background_mutation_use_case
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.backend_blend import OctoponAuthProvider
from octopon.core.config import (
    OctoponBackgroundMutationContext,
    OctoponBackgroundMutationUseCase,
)
from octopon.core.users.oauth.access_revoked import OauthAccessRevokedError
from octopon.core.users.oauth.refresh_token_encrypted import OauthRefreshTokenEncrypted
from octopon.core.users.root import UserRepository
from octopon.core.users.sub.auth_apple.oauth_client import AppleOauthClient
from octopon.core.users.sub.auth_apple.root import AuthApple, AuthAppleRepository

LOGGER = logging.getLogger(__name__)


@use_case_args
class SyncAppleUserDataDoAllArgs(UseCaseArgsBase):
    """Sync user data do all (Apple auth) args."""


@background_mutation_use_case("0 6 * * *")
class SyncAppleUserDataDoAllUseCase(
    OctoponBackgroundMutationUseCase[SyncAppleUserDataDoAllArgs, None]
):
    """Check that Apple still takes what we have for each user, and forget it if not.

    Apple does not say who they are by now, so nothing else about them changes. Whoever took our
    access away is not asked about again, until they sign in with Apple.
    """

    async def _execute(
        self,
        context: OctoponBackgroundMutationContext,
        args: SyncAppleUserDataDoAllArgs,
    ) -> None:
        """Execute the command's action."""
        if (
            self._global_properties.auth_provider
            != OctoponAuthProvider.LOCAL_GOOGLE_APPLE
        ):
            LOGGER.info("Nobody signs in with Apple here")
            return
        client = self._ports.apple_oauth_client_if_on(self._global_properties)

        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            auths = await uow.get(AuthAppleRepository).find_all_auth()

        to_ask = [
            (auth, auth.refresh_token)
            for auth in auths
            if auth.refresh_token is not None
        ]

        LOGGER.info("Asking about %d users of Apple", len(to_ask))
        done = 0
        for auth, refresh_token in to_ask:
            # Each on its own, so that one that fails does not keep the others.
            try:
                await self._sync(context.domain_context, client, auth, refresh_token)
            except Exception:
                LOGGER.exception(
                    "Could not ask Apple about the user %s", auth.user.ref_id
                )
                continue
            done += 1
        LOGGER.info("Asked about %d users of Apple", done)

    async def _sync(
        self,
        ctx: DomainContext,
        client: AppleOauthClient,
        auth: AuthApple,
        refresh_token: OauthRefreshTokenEncrypted,
    ) -> None:
        is_revoked = False
        new_token = None
        try:
            new_token = await client.check_again(refresh_token)
        except OauthAccessRevokedError:
            LOGGER.info("Apple no longer knows the user %s", auth.user.ref_id)
            is_revoked = True

        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            user = await uow.get(UserRepository).load_to_change(auth.user.ref_id)
            now = await uow.get_for(AuthApple).load_by_parent(user.ref_id)
            if now.refresh_token != refresh_token:
                # They signed in while we asked, so this is about what was before.
                return
            if is_revoked:
                await uow.get_for(AuthApple).save(now.revoked(ctx))
            elif new_token is not None:
                await uow.get_for(AuthApple).save(now.renew(ctx, new_token))
