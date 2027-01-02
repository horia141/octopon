"""Which files have what happened in runs, in Postgres."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.segment import RunSegment, RunSegmentRepository
from jupiter.framework.storage.postgres.repository import PostgresRepository
from sqlalchemy import (
    BigInteger,
    Column,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
    delete,
    insert,
    literal,
    select,
    tuple_,
)


def build_run_segment_table(metadata: MetaData) -> Table:
    """The table of the files."""
    return Table(
        "run_segment",
        metadata,
        Column("run_ref_id", Integer, ForeignKey("run.ref_id"), primary_key=True),
        Column("epoch", Integer, primary_key=True),
        Column("first_seq", BigInteger, primary_key=True),
        Column("last_seq", BigInteger, nullable=False),
        Column("object_key", String, nullable=False),
        keep_existing=True,
    )


class PostgresRunSegmentRepository(PostgresRepository, RunSegmentRepository):
    """Which files have what happened in runs, in Postgres."""

    @property
    def _table(self) -> Table:
        return build_run_segment_table(self._metadata)

    async def add(self, run_ref_id: EntityId, segment: RunSegment) -> None:
        """Say that there is another file."""
        await self._connection.execute(
            insert(self._table).values(
                run_ref_id=run_ref_id.as_int(),
                epoch=segment.first.epoch,
                first_seq=segment.first.seq,
                last_seq=segment.last.seq,
                object_key=segment.object_key,
            )
        )

    async def find_after(
        self, run_ref_id: EntityId, after: RunEventId | None
    ) -> list[RunSegment]:
        """Those that have anything after an event, in order."""
        query = (
            select(self._table)
            .where(self._table.c.run_ref_id == run_ref_id.as_int())
            .order_by(self._table.c.epoch, self._table.c.first_seq)
        )
        if after is not None:
            query = query.where(
                tuple_(self._table.c.epoch, self._table.c.last_seq)
                > tuple_(literal(after.epoch), literal(after.seq))
            )
        return [
            RunSegment(
                first=RunEventId(row.epoch, row.first_seq),
                last=RunEventId(row.epoch, row.last_seq),
                object_key=row.object_key,
            )
            for row in await self._connection.execute(query)
        ]

    async def find_last(self, run_ref_id: EntityId) -> RunEventId | None:
        """The last event that is in any of them."""
        row = (
            await self._connection.execute(
                select(self._table.c.epoch, self._table.c.last_seq)
                .where(self._table.c.run_ref_id == run_ref_id.as_int())
                .order_by(self._table.c.epoch.desc(), self._table.c.last_seq.desc())
                .limit(1)
            )
        ).first()
        return None if row is None else RunEventId(row.epoch, row.last_seq)

    async def remove_all(self, run_ref_id: EntityId) -> None:
        """Forget all files of a run."""
        await self._connection.execute(
            delete(self._table).where(self._table.c.run_ref_id == run_ref_id.as_int())
        )
