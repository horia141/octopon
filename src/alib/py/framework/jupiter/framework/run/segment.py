"""A file with some of what happened in a run."""

import abc

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.storage.repository import Repository
from jupiter.framework.value import CompositeValue, value


@value
class RunSegment(CompositeValue):
    """A file with some of what happened in a run, which is all from one worker.

    It has one event on each line, and never changes.
    """

    first: RunEventId
    last: RunEventId
    object_key: str


class RunSegmentRepository(Repository, abc.ABC):
    """The files with what happened in each run."""

    @abc.abstractmethod
    async def add(self, run_ref_id: EntityId, segment: RunSegment) -> None:
        """Say that there is another file."""

    @abc.abstractmethod
    async def find_after(
        self, run_ref_id: EntityId, after: RunEventId | None
    ) -> list[RunSegment]:
        """Those that have anything after an event, in order."""

    @abc.abstractmethod
    async def find_last(self, run_ref_id: EntityId) -> RunEventId | None:
        """The last event that is in any of them."""

    @abc.abstractmethod
    async def remove_all(self, run_ref_id: EntityId) -> None:
        """Forget all files of a run."""
