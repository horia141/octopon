"""Connecting an account at Google to that of a user."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.errors import InputValidationError
from jupiter.framework.storage.repository import DomainUnitOfWork
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.root import UserRepository
from octopon.core.users.service.load_auth_methods import LoadAuthMethodsService
from octopon.core.users.sub.auth_google.root import (
    AuthGoogle,
    AuthGoogleNotFoundError,
    AuthGoogleRepository,
)
from octopon.core.users.sub.auth_google.user_info import GoogleUserInfo


class LinkGoogleService:
    """Lets a user also sign in with the account at Google that they just showed is theirs.

    Its address can be another one than theirs here. Nothing else about them changes.
    """

    async def do_it(
        self,
        ctx: DomainContext,
        uow: DomainUnitOfWork,
        user_ref_id: EntityId,
        info: GoogleUserInfo,
    ) -> None:
        """Connect it."""
        user = await uow.get(UserRepository).load_to_change(user_ref_id)
        try:
            auth = await uow.get(AuthGoogleRepository).load_by_subject_id(
                info.subject_id
            )
        except AuthGoogleNotFoundError:
            pass
        else:
            raise InputValidationError(
                "This Google account is connected already."
                if auth.user.ref_id == user.ref_id
                # Also if they closed their account here.
                else "Somebody else here signs in with this Google account."
            )
        if UserAuthMethod.GOOGLE in await LoadAuthMethodsService().do_it(
            uow, user.ref_id
        ):
            raise InputValidationError(
                "Another Google account is connected already. Disconnect that one first."
            )
        if info.refresh_token is None:
            raise InputValidationError(
                "Connecting Google did not work. Please try again."
            )
        await uow.get_for(AuthGoogle).create(
            AuthGoogle.new_auth(
                ctx,
                user_ref_id=user.ref_id,
                subject_id=info.subject_id,
                refresh_token=info.refresh_token,
            )
        )
