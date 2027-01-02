"""The runs, in Postgres."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.realm.realm import RealmCodecRegistry
from jupiter.framework.run.run import Run, RunNotFoundError, RunRepository
from jupiter.framework.storage.postgres.repository import PostgresRootEntityRepository
from sqlalchemy import MetaData, select
from sqlalchemy.ext.asyncio import AsyncConnection


class PostgresRunRepository(PostgresRootEntityRepository[Run], RunRepository):
    """The runs, in Postgres."""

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
            not_found_err_cls=RunNotFoundError,
        )

    async def load_locked(self, ref_id: EntityId) -> Run:
        """Load a run, and have others wait who want to change it too."""
        result = (
            await self._connection.execute(
                select(self._table)
                .where(self._table.c.ref_id == ref_id.as_int())
                .with_for_update()
            )
        ).first()
        if result is None:
            raise RunNotFoundError(f"Run with id {ref_id} does not exist")
        return self._row_to_entity(result)
