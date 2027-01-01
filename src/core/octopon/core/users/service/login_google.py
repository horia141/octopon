"""Signing somebody up or in, once Google said who they are."""

from typing import Final

from jupiter.framework.context import DomainContext
from jupiter.framework.errors import InputValidationError
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.time_provider import TimeProvider
from octopon.core.common.timezone import Timezone
from octopon.core.config import OctoponGlobalProperties, OctoponPorts
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.root import User, UserAlreadyExistsButIsArchivedError
from octopon.core.users.service.sign_up import SignUpService
from octopon.core.users.sub.auth_google.root import (
    AuthGoogle,
    AuthGoogleNotFoundError,
    AuthGoogleRepository,
)
from octopon.core.users.sub.auth_google.user_info import GoogleUserInfo


class LoginGoogleService:
    """Signs somebody in whom Google told us about, and up if it is their first time.

    Only what Google calls them says which user they are. An account with the same address is
    left alone.
    """

    _ports: Final[OctoponPorts]
    _global_properties: Final[OctoponGlobalProperties]
    _time_provider: Final[TimeProvider]

    def __init__(
        self,
        ports: OctoponPorts,
        global_properties: OctoponGlobalProperties,
        time_provider: TimeProvider,
    ) -> None:
        """Constructor."""
        self._ports = ports
        self._global_properties = global_properties
        self._time_provider = time_provider

    async def do_it(
        self, ctx: DomainContext, info: GoogleUserInfo, timezone: Timezone
    ) -> tuple[User, bool]:
        """The user that they are, and whether they are new."""
        sign_up = SignUpService(self._ports, self._global_properties)

        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            user = await self._sign_in(uow, ctx, info)
            is_new = user is None
            if user is None:
                if info.refresh_token is None:
                    raise InputValidationError(
                        "Signing up with Google did not work. Please try again."
                    )
                user = await sign_up.create(
                    ctx,
                    uow,
                    email_address=info.email_address,
                    name=info.name,
                    timezone=timezone,
                    method=UserAuthMethod.GOOGLE,
                    is_theirs=info.verified,
                )
                await uow.get_for(AuthGoogle).create(
                    AuthGoogle.new_auth(
                        ctx,
                        user_ref_id=user.ref_id,
                        subject_id=info.subject_id,
                        refresh_token=info.refresh_token,
                    )
                )

        if is_new:
            await sign_up.send_code(ctx, self._time_provider, user)

        return user, is_new

    async def _sign_in(
        self,
        uow: DomainUnitOfWork,
        ctx: DomainContext,
        info: GoogleUserInfo,
    ) -> User | None:
        """The user that they are, or none if this is their first time."""
        try:
            auth = await uow.get(AuthGoogleRepository).load_by_subject_id(
                info.subject_id
            )
        except AuthGoogleNotFoundError:
            return None
        user = await uow.get_for(User).load_by_id(auth.user.ref_id, allow_archived=True)
        if user.archived:
            raise UserAlreadyExistsButIsArchivedError(
                f"The account of user {user.ref_id} was closed"
            )
        if info.refresh_token is not None:
            await uow.get_for(AuthGoogle).save(auth.renew(ctx, info.refresh_token))
        return user
