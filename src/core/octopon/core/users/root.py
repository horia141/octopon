"""A person with an account."""

import abc

from jupiter.framework.context import DomainContext
from jupiter.framework.entity import (
    ContainsAtMostOne,
    IsRefId,
    RootEntity,
    create_entity_action,
    entity,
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


@entity
class User(RootEntity):
    """A person with an account."""

    email_address: EmailAddress
    name: UserName
    timezone: Timezone

    auth_local = ContainsAtMostOne(AuthLocal, user_ref_id=IsRefId())

    @staticmethod
    @create_entity_action
    def new_user(
        ctx: DomainContext,
        email_address: EmailAddress,
        name: UserName,
        timezone: Timezone,
    ) -> "User":
        """Create a new user."""
        return User._create(
            ctx, email_address=email_address, name=name, timezone=timezone
        )


class UserAlreadyExistsError(EntityAlreadyExistsError):
    """Error raised when somebody has the email address of a new user already."""


class UserNotFoundError(EntityNotFoundError):
    """Error raised when a user does not exist."""


class UserRepository(RootEntityRepository[User], abc.ABC):
    """A repository for users."""

    @abc.abstractmethod
    async def load_by_email_address(self, email_address: EmailAddress) -> User:
        """Load a user given their email address, in capitals or not."""
