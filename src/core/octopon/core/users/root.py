"""A person with an account."""

import abc

from jupiter.framework.context import DomainContext
from jupiter.framework.entity import (
    ContainsAtMostOne,
    ContainsMany,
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
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.timezone import Timezone
from octopon.core.users.name import UserName
from octopon.core.users.sub.auth_local.root import AuthLocal
from octopon.core.users.sub.email_verification.root import EmailVerificationAttempt


@entity
class User(RootEntity):
    """A person with an account."""

    email_address: EmailAddress
    name: UserName
    timezone: Timezone
    # Whether the email address is known to be theirs, or nobody asked.
    verified: bool

    auth_local = ContainsAtMostOne(AuthLocal, user_ref_id=IsRefId())
    email_verification_attempts = ContainsMany(
        EmailVerificationAttempt, user_ref_id=IsRefId()
    )

    @staticmethod
    @create_entity_action
    def new_user(
        ctx: DomainContext,
        email_address: EmailAddress,
        name: UserName,
        timezone: Timezone,
        verified: bool,
    ) -> "User":
        """Create a new user."""
        return User._create(
            ctx,
            email_address=email_address,
            name=name,
            timezone=timezone,
            verified=verified,
        )

    @update_entity_action
    def mark_verified(self, ctx: DomainContext) -> "User":
        """Mark the user's email address as verified."""
        return self._new_version(ctx, verified=True)


class UserAlreadyExistsError(EntityAlreadyExistsError):
    """Error raised when somebody has the email address of a new user already."""


class UserNotFoundError(EntityNotFoundError):
    """Error raised when a user does not exist."""


class UserEmailAlreadyVerifiedError(Exception):
    """Error raised when the user's email address is already verified."""


class UserEmailNotVerifiedError(Exception):
    """Error raised when a user has to verify their email address first."""


class UserRepository(RootEntityRepository[User], abc.ABC):
    """A repository for users."""

    @abc.abstractmethod
    async def load_by_email_address(self, email_address: EmailAddress) -> User:
        """Load a user given their email address, in capitals or not."""
