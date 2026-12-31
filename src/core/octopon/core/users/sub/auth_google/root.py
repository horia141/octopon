"""How a user signs in with Google."""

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
from octopon.core.users.sub.auth_google.subject_id import GoogleSubjectId


@entity("User")
@secure_class
@only_in_realm(DatabaseRealm)
class AuthGoogle(StubEntity):
    """How a user signs in with Google."""

    user: ParentLink
    subject_id: GoogleSubjectId
    # There is none once Google no longer takes it.
    refresh_token: OauthRefreshTokenEncrypted | None

    @staticmethod
    @create_entity_action
    def new_auth(
        ctx: DomainContext,
        user_ref_id: EntityId,
        subject_id: GoogleSubjectId,
        refresh_token: OauthRefreshTokenEncrypted,
    ) -> "AuthGoogle":
        """Create a new auth for a user."""
        return AuthGoogle._create(
            ctx,
            user=ParentLink(user_ref_id),
            subject_id=subject_id,
            refresh_token=refresh_token,
        )

    @update_entity_action
    def renew(
        self, ctx: DomainContext, refresh_token: OauthRefreshTokenEncrypted
    ) -> "AuthGoogle":
        """Take the token that Google gave when they signed in again."""
        return self._new_version(ctx, refresh_token=refresh_token)

    @update_entity_action
    def revoked(self, ctx: DomainContext) -> "AuthGoogle":
        """Forget the token, which Google no longer takes."""
        return self._new_version(ctx, refresh_token=None)


class AuthGoogleNotFoundError(EntityNotFoundError):
    """Error raised when nobody signs in with an account at Google."""


class AuthGoogleRepository(StubEntityRepository[AuthGoogle], abc.ABC):
    """A repository for the ways to sign in with Google."""

    @abc.abstractmethod
    async def load_by_subject_id(self, subject_id: GoogleSubjectId) -> AuthGoogle:
        """Load that of an account at Google, also if the user closed theirs here."""

    @abc.abstractmethod
    async def find_all_auth(self) -> list[AuthGoogle]:
        """Find those of every user whose account is open."""
