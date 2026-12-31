"""How a user signs in with a password."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.entity import (
    IsRefId,
    OwnsAtMostOne,
    ParentLink,
    StubEntity,
    create_entity_action,
    entity,
    update_entity_action,
)
from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.realm import DatabaseRealm, only_in_realm
from jupiter.framework.secure import secure_class
from octopon.core.users.sub.auth_local.password_hash import PasswordHash
from octopon.core.users.sub.auth_local.password_new_plain import PasswordNewPlain
from octopon.core.users.sub.auth_local.password_plain import PasswordPlain
from octopon.core.users.sub.auth_local.sub.recovery_token.plain import (
    RecoveryTokenPlain,
)
from octopon.core.users.sub.auth_local.sub.recovery_token.root import RecoveryToken


class IncorrectPasswordError(Exception):
    """Exception raised when an incorrect password is provided."""


class IncorrectRecoveryTokenError(Exception):
    """Exception raised when an incorrect recovery token is provided."""


@entity("User")
@secure_class
@only_in_realm(DatabaseRealm)
class AuthLocal(StubEntity):
    """How a user signs in with a password."""

    user: ParentLink
    password_hash: PasswordHash

    recovery_token = OwnsAtMostOne(RecoveryToken, auth_local_ref_id=IsRefId())

    @staticmethod
    def new_auth(
        ctx: DomainContext,
        user_ref_id: EntityId,
        password: PasswordNewPlain,
        password_repeat: PasswordNewPlain,
    ) -> "AuthLocal":
        """Create a new auth for a user."""
        if password != password_repeat:
            raise InputValidationError("Expected the password and repeat to match")

        password_hash = PasswordHash.from_new_plain(password)

        return AuthLocal._new_auth(
            ctx,
            user_ref_id=user_ref_id,
            password_hash=password_hash,
        )

    @staticmethod
    @create_entity_action
    def _new_auth(
        ctx: DomainContext,
        user_ref_id: EntityId,
        password_hash: PasswordHash,
    ) -> "AuthLocal":
        """Create a new auth for a user."""
        return AuthLocal._create(
            ctx,
            user=ParentLink(user_ref_id),
            password_hash=password_hash,
        )

    def change_password(
        self,
        ctx: DomainContext,
        current_password: PasswordPlain,
        new_password: PasswordNewPlain,
        new_password_repeat: PasswordNewPlain,
    ) -> "AuthLocal":
        """Change the password for a user who knows the one they have."""
        if not self.check_password_against(current_password):
            raise IncorrectPasswordError("Invalid password")
        if new_password != new_password_repeat:
            raise InputValidationError("Expected the password and repeat to match")

        return self._set_password(
            ctx, new_password_hash=PasswordHash.from_new_plain(new_password)
        )

    def reset_password(
        self,
        ctx: DomainContext,
        recovery_token_entity: RecoveryToken,
        recovery_token: RecoveryTokenPlain,
        new_password: PasswordNewPlain,
        new_password_repeat: PasswordNewPlain,
    ) -> tuple["AuthLocal", RecoveryToken, RecoveryTokenPlain]:
        """Reset the password for a user by using a recovery token."""
        if not recovery_token_entity.check_recovery_token(recovery_token):
            raise IncorrectRecoveryTokenError("Invalid recovery token")
        if new_password != new_password_repeat:
            raise InputValidationError("Expected the password and repeat to match")

        new_password_hash = PasswordHash.from_new_plain(new_password)
        recovery_token_entity, new_recovery_token = recovery_token_entity.rotate(ctx)

        new_auth = self._set_password(
            ctx,
            new_password_hash=new_password_hash,
        )

        return (new_auth, recovery_token_entity, new_recovery_token)

    @update_entity_action
    def _set_password(
        self,
        ctx: DomainContext,
        new_password_hash: PasswordHash,
    ) -> "AuthLocal":
        """Sign the user in with another password from now on."""
        return self._new_version(
            ctx,
            password_hash=new_password_hash,
        )

    def check_password_against(self, password: PasswordPlain) -> bool:
        """Check a password for this auth."""
        return self.password_hash.check_against(password)
