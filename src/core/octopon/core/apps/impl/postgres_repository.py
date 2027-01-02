"""The apps, in Postgres."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.realm.realm import RealmCodecRegistry
from jupiter.framework.storage.postgres.repository import PostgresLeafEntityRepository
from octopon.core.apps.root import App, AppNotFoundError, AppRepository
from sqlalchemy import MetaData, select
from sqlalchemy.ext.asyncio import AsyncConnection


class PostgresAppRepository(PostgresLeafEntityRepository[App], AppRepository):
    """The apps, in Postgres."""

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
            not_found_err_cls=AppNotFoundError,
        )

    async def lock(self, ref_id: EntityId) -> None:
        """Have others wait who want to lock it too, until this unit of work is done."""
        await self._connection.execute(
            select(self._table.c.ref_id)
            .where(self._table.c.ref_id == ref_id.as_int())
            .with_for_update()
        )
