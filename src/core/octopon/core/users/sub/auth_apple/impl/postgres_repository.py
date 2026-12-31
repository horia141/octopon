"""The ways to sign in with Apple, in Postgres."""

from jupiter.framework.realm.realm import RealmCodecRegistry
from jupiter.framework.storage.postgres.repository import (
    PostgresStubEntityRepository,
)
from octopon.core.users.sub.auth_apple.root import (
    AuthApple,
    AuthAppleNotFoundError,
    AuthAppleRepository,
)
from octopon.core.users.sub.auth_apple.subject_id import AppleSubjectId
from sqlalchemy import MetaData, select
from sqlalchemy.ext.asyncio import AsyncConnection


class PostgresAuthAppleRepository(
    PostgresStubEntityRepository[AuthApple], AuthAppleRepository
):
    """The ways to sign in with Apple, in Postgres."""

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
            not_found_err_cls=AuthAppleNotFoundError,
        )

    async def load_by_subject_id(self, subject_id: AppleSubjectId) -> AuthApple:
        """Load that of an account at Apple, also if the user closed theirs here."""
        query_stmt = select(self._table).where(
            self._table.c.subject_id == subject_id.the_id
        )
        result = (await self._connection.execute(query_stmt)).first()
        if result is None:
            raise AuthAppleNotFoundError(
                f"Nobody signs in with the Apple account {subject_id}"
            )
        return self._row_to_entity(result)

    async def find_all_auth(self) -> list[AuthApple]:
        """Find those of every user whose account is open."""
        query_stmt = select(self._table).where(self._table.c.archived.is_(False))
        results = await self._connection.execute(query_stmt)
        return [self._row_to_entity(row) for row in results]
