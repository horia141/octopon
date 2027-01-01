"""A person with an account."""

import abc

from jupiter.framework.base.adate import ADate
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.context import DomainContext
from jupiter.framework.entity import (
    ContainsAtMostOne,
    ContainsMany,
    ContainsOne,
    IsRefId,
    RootEntity,
    create_entity_action,
    entity,
    update_entity_action,
)
from jupiter.framework.storage.repository import (
    EntityAlreadyExistsError,
    EntityNotFoundError,
    RootEntityRepository,
)
from jupiter.framework.update_action import UpdateAction
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.timezone import Timezone
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.name import UserName
from octopon.core.users.role import UserRole
from octopon.core.users.sub.auth_apple.root import AuthApple
from octopon.core.users.sub.auth_google.root import AuthGoogle
from octopon.core.users.sub.auth_local.root import AuthLocal
from octopon.core.users.sub.device.root import Device
from octopon.core.users.sub.email_verification.root import EmailVerificationAttempt
from octopon.core.users.sub.web_ui_settings.root import WebUiSettings


@entity
class User(RootEntity):
    """A person with an account. One that is closed is archived."""

    email_address: EmailAddress
    name: UserName
    timezone: Timezone
    role: UserRole
    # Whether the email address is known to be theirs, or nobody asked.
    verified: bool
    # For good, also if they sign in in another way since.
    auth_sign_up_method: UserAuthMethod

    auth_local = ContainsAtMostOne(AuthLocal, user_ref_id=IsRefId())
    auth_google = ContainsAtMostOne(AuthGoogle, user_ref_id=IsRefId())
    auth_apple = ContainsAtMostOne(AuthApple, user_ref_id=IsRefId())
    web_ui_settings = ContainsOne(WebUiSettings, user_ref_id=IsRefId())
    email_verification_attempts = ContainsMany(
        EmailVerificationAttempt, user_ref_id=IsRefId()
    )
    devices = ContainsMany(Device, user_ref_id=IsRefId())

    @staticmethod
    @create_entity_action
    def new_user(
        ctx: DomainContext,
        email_address: EmailAddress,
        name: UserName,
        timezone: Timezone,
        role: UserRole,
        verified: bool,
        auth_sign_up_method: UserAuthMethod,
    ) -> "User":
        """Create a new user."""
        return User._create(
            ctx,
            email_address=email_address,
            name=name,
            timezone=timezone,
            role=role,
            verified=verified,
            auth_sign_up_method=auth_sign_up_method,
        )

    @update_entity_action
    def mark_verified(self, ctx: DomainContext) -> "User":
        """Mark the user's email address as verified."""
        return self._new_version(ctx, verified=True)

    @update_entity_action
    def promote_to_admin(self, ctx: DomainContext) -> "User":
        """Make the user an admin of the instance."""
        return self._new_version(ctx, role=UserRole.ADMIN)

    @update_entity_action
    def sync_google_profile(
        self,
        ctx: DomainContext,
        name: UserName,
        email_address: EmailAddress,
        verified: bool,
    ) -> "User":
        """Take over what Google says about them by now.

        `verified` is whether Google knows that the address is theirs. If not, they keep the one
        that they have. It could be that of somebody else, who may have an invite.
        """
        if not verified:
            return self._new_version(ctx, name=name)
        return self._new_version(
            ctx, name=name, email_address=email_address, verified=True
        )

    @update_entity_action
    def update(
        self,
        ctx: DomainContext,
        name: UpdateAction[UserName],
        timezone: UpdateAction[Timezone],
    ) -> "User":
        """Change what they say about themselves."""
        return self._new_version(
            ctx,
            name=name.or_else(self.name),
            timezone=timezone.or_else(self.timezone),
        )

    def local_date(self, when: Timestamp) -> ADate:
        """The day it is for the user at a moment."""
        return ADate.from_date(when.value.in_timezone(str(self.timezone)).date())


class UserAlreadyExistsError(EntityAlreadyExistsError):
    """Error raised when somebody has the email address of a new user already."""


class UserAlreadyExistsButIsArchivedError(EntityAlreadyExistsError):
    """Error raised when the email address of a new user is of a closed account."""


class UserNotFoundError(EntityNotFoundError):
    """Error raised when a user does not exist."""


class UserEmailAlreadyVerifiedError(Exception):
    """Error raised when the user's email address is already verified."""


class UserEmailNotVerifiedError(Exception):
    """Error raised when a user has to verify their email address first."""


class UserRepository(RootEntityRepository[User], abc.ABC):
    """A repository for users."""

    @abc.abstractmethod
    async def load_by_email_address(
        self, email_address: EmailAddress, *, allow_archived: bool = False
    ) -> User:
        """Load a user given their email address, in capitals or not."""

    @abc.abstractmethod
    async def load_to_change(self, ref_id: EntityId) -> User:
        """Load a user, and have others who want to change them wait until this is done.

        What is saved is all of the user. So without this, somebody who changes their
        name could undo that an admin removed or promoted them at the same moment.
        """

    @abc.abstractmethod
    async def has_any(self) -> bool:
        """Whether anybody ever signed up, also if their account is closed by now.

        While nobody has, others who ask wait until this unit of work is done. So only
        one of them is the first.
        """
