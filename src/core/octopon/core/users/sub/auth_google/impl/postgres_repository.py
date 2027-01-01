"""The ways to sign in with Google, in Postgres."""

from jupiter.framework.realm.realm import RealmCodecRegistry
from jupiter.framework.storage.postgres.repository import (
    PostgresStubEntityRepository,
)
from octopon.core.users.sub.auth_google.root import (
    AuthGoogle,
    AuthGoogleNotFoundError,
    AuthGoogleRepository,
)
from octopon.core.users.sub.auth_google.subject_id import GoogleSubjectId
from sqlalchemy import MetaData, select
from sqlalchemy.ext.asyncio import AsyncConnection


class PostgresAuthGoogleRepository(
    PostgresStubEntityRepository[AuthGoogle], AuthGoogleRepository
):
    """The ways to sign in with Google, in Postgres."""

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
            not_found_err_cls=AuthGoogleNotFoundError,
        )

    async def load_by_subject_id(self, subject_id: GoogleSubjectId) -> AuthGoogle:
        """Load that of an account at Google, also if the user closed theirs here."""
        query_stmt = select(self._table).where(
            self._table.c.subject_id == subject_id.the_id
        )
        result = (await self._connection.execute(query_stmt)).first()
        if result is None:
            raise AuthGoogleNotFoundError(
                f"Nobody signs in with the Google account {subject_id}"
            )
        return self._row_to_entity(result)

    async def find_all_auth(self) -> list[AuthGoogle]:
        """Find those of every user whose account is open."""
        query_stmt = select(self._table).where(self._table.c.archived.is_(False))
        results = await self._connection.execute(query_stmt)
        return [self._row_to_entity(row) for row in results]
