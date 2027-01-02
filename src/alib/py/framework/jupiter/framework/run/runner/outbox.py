"""What a worker says."""

import asyncio
import logging
from dataclasses import replace
from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.agent.writing import AgentWriting
from jupiter.framework.run.bus.bus import RunBus, RunBusError
from jupiter.framework.run.message.event import RunEvent, RunHappening
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.worker_sign import RunWorkerSign
from jupiter.framework.run.runner.pace import RunPace
from jupiter.framework.time_provider import TimeProvider

LOGGER = logging.getLogger(__name__)


class RunOutbox:
    """What a worker says, which it remembers until that is saved.

    The bus can lose what it has. Each time before the worker says something, it looks how
    much of what it said is there, and says the rest again.
    """

    _bus: Final[RunBus]
    _run_ref_id: Final[EntityId]
    _epoch: Final[int]
    _time_provider: Final[TimeProvider]
    _pace: Final[RunPace]
    # All that is not saved, in order, with what was not even sent at the end.
    _open: list[RunEvent]
    # How much was sent. Nothing of it changes any more.
    _sent: RunEventId
    _said: RunEventId
    _something_new: Final[asyncio.Event]
    _saved: Final[asyncio.Event]

    def __init__(
        self,
        bus: RunBus,
        run_ref_id: EntityId,
        epoch: int,
        time_provider: TimeProvider,
        pace: RunPace,
    ) -> None:
        """Constructor."""
        self._bus = bus
        self._run_ref_id = run_ref_id
        self._epoch = epoch
        self._time_provider = time_provider
        self._pace = pace
        self._open = []
        self._sent = self._said = RunEventId(epoch, 0)
        self._something_new = asyncio.Event()
        self._saved = asyncio.Event()
        self._saved.set()

    def put(self, what: RunHappening) -> None:
        """Say something, which is on its way soon."""
        self._something_new.set()
        last = self._open[-1] if self._open else None
        if (
            isinstance(what, AgentWriting)
            and last is not None
            and isinstance(last.what, AgentWriting)
            and last.event_id > self._sent
        ):
            self._open[-1] = replace(
                last, what=AgentWriting(last.what.text + what.text)
            )
            return
        self._said = RunEventId(self._epoch, self._said.seq + 1)
        event = RunEvent(
            event_id=self._said, time=self._time_provider.get_current_time(), what=what
        )
        self._open.append(event)
        if event.is_kept:
            self._saved.clear()

    def saved(self, through: RunEventId) -> None:
        """Forget what is saved."""
        self._open = [event for event in self._open if event.event_id > through]
        if not any(event.is_kept for event in self._open):
            self._saved.set()

    async def wait_until_saved(self) -> bool:
        """Wait for all that has to be saved to be so, unless that takes too long."""
        try:
            async with asyncio.timeout(self._pace.until_saved):
                await self._saved.wait()
        except TimeoutError:
            return False
        return True

    async def keep_sending(self) -> None:
        """Send what there is to say, and a sign of life when there is nothing."""
        while True:
            try:
                async with asyncio.timeout(self._pace.between_signs):
                    await self._something_new.wait()
            except TimeoutError:
                self.put(RunWorkerSign(leaving=False))
            try:
                await self.send()
            except RunBusError:
                LOGGER.warning("Could not say how run %s is", self._run_ref_id)
                await asyncio.sleep(self._pace.before_retry)
            await asyncio.sleep(self._pace.between_batches)

    async def send(self) -> None:
        """Send all that is not there, which can include what was sent before."""
        there = await self._bus.last_published(self._run_ref_id)
        batch = [
            event for event in self._open if there is None or event.event_id > there
        ]
        sending = self._said
        self._sent = sending
        self._something_new.clear()
        try:
            await self._bus.publish(self._run_ref_id, batch)
        except RunBusError:
            self._something_new.set()
            raise
        # What is not kept is not worth saying twice.
        self._open = [
            event for event in self._open if event.is_kept or event.event_id > sending
        ]
