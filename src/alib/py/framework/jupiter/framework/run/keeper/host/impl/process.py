"""Workers that are plain processes on this machine."""

import asyncio
import logging
import shutil
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.bus.access import RunBusAccess
from jupiter.framework.run.keeper.host.host import RunHost, worker_environment

LOGGER = logging.getLogger(__name__)

# How long a worker has to stop by itself, before it is killed.
_STOPS_IN_SECONDS: Final[float] = 3


@dataclass(frozen=True)
class _Worker:
    """A worker that was started."""

    process: asyncio.subprocess.Process
    folder: Path
    # Waits for it to end, and cleans up.
    ending: asyncio.Task[None]


class ProcessRunHost(RunHost):
    """Workers that are plain processes on this machine, and stop together with this program.

    Nothing keeps them from anything that this program can do. So they are only for an agent
    that pretends.
    """

    _command: Final[Sequence[str]]
    _environment: Final[Mapping[str, str]]
    _workers: Final[dict[tuple[EntityId, int], _Worker]]

    def __init__(self, command: Sequence[str], environment: Mapping[str, str]) -> None:
        """Constructor. A worker gets this environment, and nothing of that of this program."""
        self._command = command
        self._environment = environment
        self._workers = {}

    async def start(
        self, run_ref_id: EntityId, epoch: int, access: RunBusAccess
    ) -> None:
        """Start a worker for a run, in a folder of its own."""
        folder = Path(tempfile.mkdtemp(prefix=f"run-{run_ref_id}-{epoch}-"))
        # What it says goes where this program says things too.
        process = await asyncio.create_subprocess_exec(
            *self._command,
            env={
                **self._environment,
                **worker_environment(run_ref_id, epoch, access, folder),
            },
        )
        key = (run_ref_id, epoch)

        async def clean_up() -> None:
            code = await process.wait()
            LOGGER.info("The worker of run %s ended with %s", run_ref_id, code)
            shutil.rmtree(folder, ignore_errors=True)
            del self._workers[key]

        self._workers[key] = _Worker(process, folder, asyncio.create_task(clean_up()))

    async def is_there(self, run_ref_id: EntityId, epoch: int) -> bool:
        """Whether a worker still runs."""
        return (run_ref_id, epoch) in self._workers

    async def find_all(self) -> list[tuple[EntityId, int]]:
        """All workers that are there, which this program started."""
        return list(self._workers)

    async def stop(self, run_ref_id: EntityId, epoch: int) -> None:
        """Stop a worker, whatever it is doing."""
        worker = self._workers.get((run_ref_id, epoch))
        if worker is None:
            return
        worker.process.terminate()
        try:
            async with asyncio.timeout(_STOPS_IN_SECONDS):
                await asyncio.shield(worker.ending)
        except TimeoutError:
            worker.process.kill()
            await worker.ending

    async def close(self) -> None:
        """Stop all of them."""
        await asyncio.gather(*(self.stop(*key) for key in list(self._workers)))
