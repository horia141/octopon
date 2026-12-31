"""The user a guest call acts for, as its session says."""

from jupiter.framework.auth.auth_token import InvalidAuthTokenError
from jupiter.framework.storage.repository import DomainUnitOfWork
from octopon.core.config import OctoponGuestMutationContext
from octopon.core.users.root import User


class LoadSessionUserService:
    """Loads the user whose session a guest call carries.

    Until their email address is verified, the logged in use cases are closed to
    a user. Verifying it is still theirs alone, so it goes by the token that
    signing up gave them, and never by a user id that the caller names.
    """

    async def do_it(
        self, uow: DomainUnitOfWork, context: OctoponGuestMutationContext
    ) -> User:
        """The user of the session, or a refusal for a call without one."""
        if context.auth_token is None:
            raise InvalidAuthTokenError("Sign in first")
        return await uow.get_for(User).load_by_id(context.auth_token.user_ref_id)
