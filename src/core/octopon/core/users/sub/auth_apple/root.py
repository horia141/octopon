"""How a user signs in with Apple."""

import abc

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.entity import (
    ParentLink,
    StubEntity,
    create_entity_action,
    entity,
    update_entity_action,
)
from jupiter.framework.realm.realm import DatabaseRealm, only_in_realm
from jupiter.framework.secure import secure_class
from jupiter.framework.storage.repository import (
    EntityNotFoundError,
    StubEntityRepository,
)
from octopon.core.users.oauth.refresh_token_encrypted import OauthRefreshTokenEncrypted
from octopon.core.users.sub.auth_apple.subject_id import AppleSubjectId


@entity("User")
@secure_class
@only_in_realm(DatabaseRealm)
class AuthApple(StubEntity):
    """How a user signs in with Apple."""

    user: ParentLink
    subject_id: AppleSubjectId
    # There is none once we gave it back, or once Apple no longer takes it.
    refresh_token: OauthRefreshTokenEncrypted | None

    @staticmethod
    @create_entity_action
    def new_auth(
        ctx: DomainContext,
        user_ref_id: EntityId,
        subject_id: AppleSubjectId,
        refresh_token: OauthRefreshTokenEncrypted,
    ) -> "AuthApple":
        """Create a new auth for a user."""
        return AuthApple._create(
            ctx,
            user=ParentLink(user_ref_id),
            subject_id=subject_id,
            refresh_token=refresh_token,
        )

    @update_entity_action
    def renew(
        self, ctx: DomainContext, refresh_token: OauthRefreshTokenEncrypted
    ) -> "AuthApple":
        """Take the token that Apple gave when they signed in again."""
        return self._new_version(ctx, refresh_token=refresh_token)

    @update_entity_action
    def revoked(self, ctx: DomainContext) -> "AuthApple":
        """Forget the token, which Apple no longer takes."""
        return self._new_version(ctx, refresh_token=None)


class AuthAppleNotFoundError(EntityNotFoundError):
    """Error raised when nobody signs in with an account at Apple."""


class AuthAppleRepository(StubEntityRepository[AuthApple], abc.ABC):
    """A repository for the ways to sign in with Apple."""

    @abc.abstractmethod
    async def load_by_subject_id(self, subject_id: AppleSubjectId) -> AuthApple:
        """Load that of an account at Apple, also if the user closed theirs here."""

    @abc.abstractmethod
    async def find_all_auth(self) -> list[AuthApple]:
        """Find those of every user whose account is open."""
