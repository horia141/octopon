"""Use case for taking over what people changed at Google."""

import logging

from jupiter.framework.context import DomainContext
from jupiter.framework.use_case import background_mutation_use_case
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.backend_blend import OctoponAuthProvider
from octopon.core.config import (
    OctoponBackgroundMutationContext,
    OctoponBackgroundMutationUseCase,
)
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.oauth.access_revoked import OauthAccessRevokedError
from octopon.core.users.oauth.refresh_token_encrypted import OauthRefreshTokenEncrypted
from octopon.core.users.root import User, UserRepository
from octopon.core.users.sub.auth_google.oauth_client import GoogleOauthClient
from octopon.core.users.sub.auth_google.root import AuthGoogle, AuthGoogleRepository
from octopon.core.users.sub.auth_google.user_info import GoogleUserInfo

LOGGER = logging.getLogger(__name__)


@use_case_args
class SyncGoogleUserDataDoAllArgs(UseCaseArgsBase):
    """Sync user data do all (Google auth) args."""


@background_mutation_use_case("0 5 * * *")
class SyncGoogleUserDataDoAllUseCase(
    OctoponBackgroundMutationUseCase[SyncGoogleUserDataDoAllArgs, None]
):
    """Give those who signed up with Google the name and address that they have there by now.

    For those who only connected it nothing changes. Their address is also what they sign in with
    next to a password, so Google has no say in it.

    Whoever took our access away is not asked about again, until they sign in with Google.
    """

    async def _execute(
        self,
        context: OctoponBackgroundMutationContext,
        args: SyncGoogleUserDataDoAllArgs,
    ) -> None:
        """Execute the command's action."""
        if (
            self._global_properties.auth_provider
            != OctoponAuthProvider.LOCAL_GOOGLE_APPLE
        ):
            LOGGER.info("Nobody signs in with Google here")
            return
        client = self._ports.google_oauth_client_if_on(self._global_properties)

        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            auths = await uow.get(AuthGoogleRepository).find_all_auth()

        to_ask = [
            (auth, auth.refresh_token)
            for auth in auths
            if auth.refresh_token is not None
        ]

        LOGGER.info("Asking about %d users of Google", len(to_ask))
        done = 0
        for auth, refresh_token in to_ask:
            # Each on its own, so that one that fails does not keep the others.
            try:
                await self._sync(context.domain_context, client, auth, refresh_token)
            except Exception:
                LOGGER.exception(
                    "Could not ask Google about the user %s", auth.user.ref_id
                )
                continue
            done += 1
        LOGGER.info("Asked about %d users of Google", done)

    async def _sync(
        self,
        ctx: DomainContext,
        client: GoogleOauthClient,
        auth: AuthGoogle,
        refresh_token: OauthRefreshTokenEncrypted,
    ) -> None:
        info: GoogleUserInfo | None
        try:
            info = await client.get_user_info_again(refresh_token)
        except OauthAccessRevokedError:
            LOGGER.info("Google no longer tells us about the user %s", auth.user.ref_id)
            info = None

        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            user = await uow.get(UserRepository).load_to_change(auth.user.ref_id)
            now = await uow.get_for(AuthGoogle).load_by_parent(user.ref_id)
            if now.refresh_token != refresh_token:
                # They signed in while we asked, so this is about what was before.
                return
            if info is None:
                await uow.get_for(AuthGoogle).save(now.revoked(ctx))
                return
            if info.refresh_token is not None:
                await uow.get_for(AuthGoogle).save(now.renew(ctx, info.refresh_token))
            if user.auth_sign_up_method != UserAuthMethod.GOOGLE:
                return
            synced = user.sync_google_profile(
                ctx, info.name, info.email_address, info.verified
            )
            if (synced.name, synced.email_address, synced.verified) != (
                user.name,
                user.email_address,
                user.verified,
            ):
                await uow.get_for(User).save(synced)
                LOGGER.info("Took over what changed about the user %s", user.ref_id)
