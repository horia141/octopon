"""Who looks after which run, in Postgres."""

from datetime import timedelta

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.lease import RunLeaseRepository
from jupiter.framework.storage.postgres.repository import PostgresRepository
from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
    delete,
    func,
    or_,
)
from sqlalchemy.dialects.postgresql import insert


def build_run_lease_table(metadata: MetaData) -> Table:
    """The table of who looks after which run."""
    return Table(
        "run_lease",
        metadata,
        Column("run_ref_id", Integer, ForeignKey("run.ref_id"), primary_key=True),
        Column("keeper", String, nullable=False),
        Column("until", DateTime(timezone=True), nullable=False),
        keep_existing=True,
    )


class PostgresRunLeaseRepository(PostgresRepository, RunLeaseRepository):
    """Who looks after which run, in Postgres."""

    @property
    def _table(self) -> Table:
        return build_run_lease_table(self._metadata)

    async def take(self, run_ref_id: EntityId, keeper: str, seconds: float) -> bool:
        """Look after a run from now on, or for longer, unless somebody else does."""
        until = func.clock_timestamp() + timedelta(seconds=seconds)
        taken = await self._connection.execute(
            insert(self._table)
            .values(run_ref_id=run_ref_id.as_int(), keeper=keeper, until=until)
            .on_conflict_do_update(
                index_elements=[self._table.c.run_ref_id],
                set_={"keeper": keeper, "until": until},
                where=or_(
                    self._table.c.keeper == keeper,
                    self._table.c.until < func.clock_timestamp(),
                ),
            )
            .returning(self._table.c.run_ref_id)
        )
        return taken.first() is not None

    async def give_back(self, run_ref_id: EntityId, keeper: str) -> None:
        """Stop looking after a run."""
        await self._connection.execute(
            delete(self._table)
            .where(self._table.c.run_ref_id == run_ref_id.as_int())
            .where(self._table.c.keeper == keeper)
        )

    async def remove(self, run_ref_id: EntityId) -> None:
        """Forget who looked after a run, whoever that was."""
        await self._connection.execute(
            delete(self._table).where(self._table.c.run_ref_id == run_ref_id.as_int())
        )
