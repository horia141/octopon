"""Who looks after a run."""

import abc

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.storage.repository import Repository


class RunLeaseRepository(Repository, abc.ABC):
    """Who looks after which run, each for a short while at a time.

    Whoever does not say in time that it is still there loses it to whoever asks first. The
    clock is that of the database, which is the same for all of them.
    """

    @abc.abstractmethod
    async def take(self, run_ref_id: EntityId, keeper: str, seconds: float) -> bool:
        """Look after a run from now on, or for longer. Says no if somebody else does."""

    @abc.abstractmethod
    async def give_back(self, run_ref_id: EntityId, keeper: str) -> None:
        """Stop looking after a run."""

    @abc.abstractmethod
    async def remove(self, run_ref_id: EntityId) -> None:
        """Forget who looked after a run, whoever that was."""
