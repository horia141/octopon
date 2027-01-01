"""The users, in Postgres."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.realm.realm import RealmCodecRegistry
from jupiter.framework.storage.archived_filter import archived_filter
from jupiter.framework.storage.postgres.repository import (
    PostgresRootEntityRepository,
)
from octopon.core.common.email_address import EmailAddress
from octopon.core.users.root import (
    User,
    UserAlreadyExistsError,
    UserNotFoundError,
    UserRepository,
)
from sqlalchemy import MetaData, func, select, text
from sqlalchemy.ext.asyncio import AsyncConnection


class PostgresUserRepository(PostgresRootEntityRepository[User], UserRepository):
    """The users, in Postgres."""

    def __init__(
        self,
        realm_codec_registry: RealmCodecRegistry,
        connection: AsyncConnection,
        metadata: MetaData,
    ) -> None:
        """Constructor."""
        super().__init__(
            realm_codec_registry,
            connection,
            metadata,
            already_exists_err_cls=UserAlreadyExistsError,
            not_found_err_cls=UserNotFoundError,
        )

    async def load_by_email_address(
        self, email_address: EmailAddress, *, allow_archived: bool = False
    ) -> User:
        """Load a user given their email address, in capitals or not."""
        query_stmt = select(self._table).where(
            func.lower(self._table.c.email_address)
            == func.lower(email_address.the_address),
            archived_filter(self._table, allow_archived),
        )
        result = (await self._connection.execute(query_stmt)).first()
        if result is None:
            raise UserNotFoundError(f"User with email {email_address} does not exist")
        return self._row_to_entity(result)

    async def load_to_change(self, ref_id: EntityId) -> User:
        """Load a user, and have others who want to change them wait until this is done."""
        # The weaker of the two locks, as others may still refer to the user meanwhile.
        await self._connection.execute(
            select(self._table.c.ref_id)
            .where(self._table.c.ref_id == ref_id.as_int())
            .with_for_update(key_share=True)
        )
        return await self.load_by_id(ref_id)

    async def has_any(self) -> bool:
        """Whether anybody ever signed up, also if their account is closed by now."""
        query_stmt = select(self._table.c.ref_id).limit(1)
        if (await self._connection.execute(query_stmt)).first() is not None:
            return True
        await self._connection.execute(
            text('LOCK TABLE "user" IN SHARE ROW EXCLUSIVE MODE')
        )
        return (await self._connection.execute(query_stmt)).first() is not None
