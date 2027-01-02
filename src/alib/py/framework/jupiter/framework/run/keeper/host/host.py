"""Where workers run."""

import abc

from jupiter.framework.base.entity_id import EntityId


class RunHost(abc.ABC):
    """Where workers run. Each is known by its run and its epoch."""

    @abc.abstractmethod
    async def start(self, run_ref_id: EntityId, epoch: int) -> None:
        """Start a worker for a run."""

    @abc.abstractmethod
    async def is_there(self, run_ref_id: EntityId, epoch: int) -> bool:
        """Whether a worker still runs."""

    @abc.abstractmethod
    async def stop(self, run_ref_id: EntityId, epoch: int) -> None:
        """Stop a worker, whatever it is doing. It may be gone already."""

    @abc.abstractmethod
    async def close(self) -> None:
        """Stop the workers that cannot go on without this program."""
