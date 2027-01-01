"""What signing up does, whichever way somebody signs in."""

import logging
from typing import Final

from jupiter.framework.context import DomainContext
from jupiter.framework.errors import InputValidationError
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.time_provider import TimeProvider
from octopon.core.backend_blend import OctoponEmailVerificationStrategy
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.timezone import Timezone
from octopon.core.config import OctoponGlobalProperties, OctoponPorts
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.name import UserName
from octopon.core.users.role import UserRole
from octopon.core.users.root import (
    User,
    UserAlreadyExistsButIsArchivedError,
    UserNotFoundError,
    UserRepository,
)
from octopon.core.users.service.load_auth_methods import LoadAuthMethodsService
from octopon.core.users.sub.email_verification.email_sender import EmailSendError
from octopon.core.users.sub.email_verification.service.create_email_verification_attempt import (
    CreateEmailVerificationAttemptService,
)
from octopon.core.users.sub.web_ui_settings.root import WebUiSettings

_SIGN_IN_WITH: Final[dict[UserAuthMethod, str]] = {
    UserAuthMethod.LOCAL: "your password",
    UserAuthMethod.GOOGLE: "Google",
    UserAuthMethod.APPLE: "Apple",
}

LOGGER = logging.getLogger(__name__)


class SignUpService:
    """What signing up does, whichever way somebody signs in.

    First `create` them, with what they sign in with in the same unit of work. Once that is
    saved, `send_code` to those who have to enter one.
    """

    _ports: Final[OctoponPorts]
    _global_properties: Final[OctoponGlobalProperties]

    def __init__(
        self, ports: OctoponPorts, global_properties: OctoponGlobalProperties
    ) -> None:
        """Constructor."""
        self._ports = ports
        self._global_properties = global_properties

    async def create(
        self,
        ctx: DomainContext,
        uow: DomainUnitOfWork,
        *,
        email_address: EmailAddress,
        name: UserName,
        timezone: Timezone,
        method: UserAuthMethod,
        is_theirs: bool,
    ) -> User:
        """Create the user, unless their address has an account already.

        `is_theirs` is whether somebody whom we trust says that the address is.
        """
        await self._check_address(uow, email_address, method, is_theirs)
        user = await uow.get_for(User).create(
            User.new_user(
                ctx,
                email_address=email_address,
                name=name,
                timezone=timezone,
                # Whoever is there first looks after the instance.
                role=(
                    UserRole.STANDARD
                    if await uow.get(UserRepository).has_any()
                    else UserRole.ADMIN
                ),
                verified=is_theirs
                or self._global_properties.email_verification_strategy
                == OctoponEmailVerificationStrategy.NONE,
                auth_sign_up_method=method,
            )
        )
        await uow.get_for(WebUiSettings).create(
            WebUiSettings.new_web_ui_settings(ctx, user_ref_id=user.ref_id)
        )
        return user

    async def send_code(
        self, ctx: DomainContext, time_provider: TimeProvider, user: User
    ) -> None:
        """Send them the code that they have to enter, if they have to."""
        if user.verified:
            return
        try:
            await CreateEmailVerificationAttemptService(
                self._ports.domain_storage_engine,
                self._ports.email_sender,
                self._global_properties.env,
            ).do_it(
                ctx=ctx,
                right_now=time_provider.get_current_time(),
                user_id=user.ref_id,
            )
        except EmailSendError:
            # They have an account by now, and can ask for another code.
            LOGGER.exception("Could not send the code of a new user")

    async def _check_address(
        self,
        uow: DomainUnitOfWork,
        email_address: EmailAddress,
        method: UserAuthMethod,
        is_theirs: bool,
    ) -> None:
        """Fail if there is an account with the address, open or closed."""
        try:
            user = await uow.get(UserRepository).load_by_email_address(
                email_address, allow_archived=True
            )
        except UserNotFoundError:
            return
        if user.archived:
            raise UserAlreadyExistsButIsArchivedError(
                f"The account with email {email_address} was closed"
            )
        if not is_theirs:
            # They only hear that it is taken, which is what creating the user fails with. How it
            # signs in is for whoever has it.
            return
        methods = await LoadAuthMethodsService().do_it(uow, user.ref_id)
        raise InputValidationError(
            f"You have an account with the address {email_address} already. "
            f"Sign in with {' or '.join(_SIGN_IN_WITH[it] for it in methods)} instead. "
            f"You can then connect {_SIGN_IN_WITH[method]} on your account page."
        )
