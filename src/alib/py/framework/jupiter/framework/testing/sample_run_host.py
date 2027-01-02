"""Workers that run in the program of the test, with an agent that only pretends."""

import asyncio
import tempfile
from pathlib import Path
from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.agent.agent import Agent
from jupiter.framework.run.agent.impl.pretend import PretendAgent
from jupiter.framework.run.agent_use_case import find_agent_use_cases
from jupiter.framework.run.bus.access import RunBusAccess
from jupiter.framework.run.bus.bus import RunBus
from jupiter.framework.run.keeper.host.host import RunHost
from jupiter.framework.run.runner.pace import RunPace
from jupiter.framework.run.runner.runner import RunRunner
from jupiter.framework.testing import sample_run_world
from jupiter.framework.testing.sample_run_world import run_codecs
from jupiter.framework.time_provider import CronRunTimeProvider

# It does what it can at once, and leaves soon.
QUICK_WORKER: Final[RunPace] = RunPace(
    between_batches=0.001,
    between_signs=0.05,
    idle=0.3,
    until_saved=1,
    before_retry=0.01,
)


class SampleRunHost(RunHost):
    """Workers that run in the program of the test.

    They go on when what looks after them closes, as those in containers do.
    """

    # The workers that were started, in order.
    started: Final[list[tuple[EntityId, int]]]
    # Each of them gets a folder in this one.
    folder: Final[Path]
    # What works in those that start from now on.
    agent: Agent
    # Have those that start from now on be gone at once.
    loses_workers: bool

    def __init__(
        self,
        bus: RunBus,
        folder: Path,
        pace: RunPace = QUICK_WORKER,
        agent: Agent | None = None,
    ) -> None:
        """Constructor."""
        self._bus = bus
        self.folder = folder
        self._pace = pace
        self.agent = agent or PretendAgent(pause_seconds=0.005)
        self._workers: dict[tuple[EntityId, int], asyncio.Task[None]] = {}
        self.started = []
        self.loses_workers = False

    async def start(
        self, run_ref_id: EntityId, epoch: int, access: RunBusAccess
    ) -> None:
        """Start a worker for a run, in a folder of its own. It has the bus already."""
        self.started.append((run_ref_id, epoch))
        if self.loses_workers:
            return
        runner = RunRunner(
            self._bus,
            self.agent,
            find_agent_use_cases(sample_run_world),
            run_codecs(),
            CronRunTimeProvider(),
            run_ref_id=run_ref_id,
            epoch=epoch,
            folder=Path(tempfile.mkdtemp(dir=self.folder)),
            pace=self._pace,
        )
        self._workers[(run_ref_id, epoch)] = asyncio.create_task(runner.work())

    async def is_there(self, run_ref_id: EntityId, epoch: int) -> bool:
        """Whether a worker still runs."""
        worker = self._workers.get((run_ref_id, epoch))
        return worker is not None and not worker.done()

    async def find_all(self) -> list[tuple[EntityId, int]]:
        """All workers that are there."""
        return [key for key, worker in self._workers.items() if not worker.done()]

    async def stop(self, run_ref_id: EntityId, epoch: int) -> None:
        """Stop a worker, whatever it is doing."""
        if worker := self._workers.get((run_ref_id, epoch)):
            worker.cancel()
            await asyncio.gather(worker, return_exceptions=True)

    async def close(self) -> None:
        """Leave them, as they can go on."""

    async def stop_all(self) -> None:
        """Stop all of them, as the machine that they are on is gone."""
        for key in list(self._workers):
            await self.stop(*key)
