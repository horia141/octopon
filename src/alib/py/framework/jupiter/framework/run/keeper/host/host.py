"""Where workers run."""

import abc
from pathlib import Path
from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.bus.access import RunBusAccess

# How a worker knows what it is for, where it can work, and how it is let in to the bus.
RUN_REF_ID_ENV: Final[str] = "RUN_REF_ID"
RUN_EPOCH_ENV: Final[str] = "RUN_EPOCH"
RUN_FOLDER_ENV: Final[str] = "RUN_WORK_PATH"
RUN_BUS_USER_ENV: Final[str] = "RUN_BUS_USER"
RUN_BUS_PASSWORD_ENV: Final[str] = "RUN_BUS_PASSWORD"  # nosec B105: only its name


class RunHost(abc.ABC):
    """Where workers run. Each is known by its run and its epoch."""

    @abc.abstractmethod
    async def start(
        self, run_ref_id: EntityId, epoch: int, access: RunBusAccess
    ) -> None:
        """Start a worker for a run, which is let in to the bus with this access."""

    @abc.abstractmethod
    async def is_there(self, run_ref_id: EntityId, epoch: int) -> bool:
        """Whether a worker still runs."""

    @abc.abstractmethod
    async def find_all(self) -> list[tuple[EntityId, int]]:
        """All workers that are there, also if nobody knows of them any more."""

    @abc.abstractmethod
    async def stop(self, run_ref_id: EntityId, epoch: int) -> None:
        """Stop a worker, whatever it is doing. It may be gone already."""

    @abc.abstractmethod
    async def close(self) -> None:
        """Stop the workers that cannot go on without this program."""


def worker_environment(
    run_ref_id: EntityId, epoch: int, access: RunBusAccess, folder: Path
) -> dict[str, str]:
    """What a worker has in its environment, wherever it runs."""
    return {
        RUN_REF_ID_ENV: str(run_ref_id),
        RUN_EPOCH_ENV: str(epoch),
        RUN_FOLDER_ENV: str(folder),
        RUN_BUS_USER_ENV: access.user,
        RUN_BUS_PASSWORD_ENV: access.password,
    }
