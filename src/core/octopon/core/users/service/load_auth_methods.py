"""What a user can sign in with."""

from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.entity import StubEntity
from jupiter.framework.storage.repository import DomainUnitOfWork, EntityNotFoundError
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.sub.auth_apple.root import AuthApple
from octopon.core.users.sub.auth_google.root import AuthGoogle
from octopon.core.users.sub.auth_local.root import AuthLocal

_KINDS: Final[dict[UserAuthMethod, type[StubEntity]]] = {
    UserAuthMethod.LOCAL: AuthLocal,
    UserAuthMethod.GOOGLE: AuthGoogle,
    UserAuthMethod.APPLE: AuthApple,
}


class LoadAuthMethodsService:
    """What a user can sign in with. It is always at least one."""

    async def do_it(
        self, uow: DomainUnitOfWork, user_ref_id: EntityId
    ) -> list[UserAuthMethod]:
        """In the order that they are always shown in."""
        methods = []
        for method, kind in _KINDS.items():
            try:
                await uow.get_for(kind).load_by_parent(user_ref_id)
            except EntityNotFoundError:
                continue
            methods.append(method)
        return methods
