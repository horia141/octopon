"""Connecting an account at Apple to that of a user."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.errors import InputValidationError
from jupiter.framework.storage.repository import DomainUnitOfWork
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.root import UserRepository
from octopon.core.users.service.load_auth_methods import LoadAuthMethodsService
from octopon.core.users.sub.auth_apple.root import (
    AuthApple,
    AuthAppleNotFoundError,
    AuthAppleRepository,
)
from octopon.core.users.sub.auth_apple.user_info import AppleUserInfo


class LinkAppleService:
    """Lets a user also sign in with the account at Apple that they just showed is theirs.

    Its address can be another one than theirs here. Nothing else about them changes.
    """

    async def do_it(
        self,
        ctx: DomainContext,
        uow: DomainUnitOfWork,
        user_ref_id: EntityId,
        info: AppleUserInfo,
    ) -> None:
        """Connect it."""
        user = await uow.get(UserRepository).load_to_change(user_ref_id)
        try:
            auth = await uow.get(AuthAppleRepository).load_by_subject_id(
                info.subject_id
            )
        except AuthAppleNotFoundError:
            pass
        else:
            raise InputValidationError(
                "This Apple account is connected already."
                if auth.user.ref_id == user.ref_id
                # Also if they closed their account here.
                else "Somebody else here signs in with this Apple account."
            )
        if UserAuthMethod.APPLE in await LoadAuthMethodsService().do_it(
            uow, user.ref_id
        ):
            raise InputValidationError(
                "Another Apple account is connected already. Disconnect that one first."
            )
        if info.refresh_token is None:
            raise InputValidationError(
                "Connecting Apple did not work. Please try again."
            )
        await uow.get_for(AuthApple).create(
            AuthApple.new_auth(
                ctx,
                user_ref_id=user.ref_id,
                subject_id=info.subject_id,
                refresh_token=info.refresh_token,
            )
        )
