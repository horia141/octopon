"""Following what happens in a run."""

import asyncio
import json
import logging
import time
from collections.abc import AsyncGenerator
from dataclasses import dataclass
from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.object_store.object_store import ObjectNotFoundError
from jupiter.framework.realm.realm import RealmCodecRegistry
from jupiter.framework.run.bus.bus import RunBusError
from jupiter.framework.run.command import RunCommand
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.worker_sign import RunWorkerSign
from jupiter.framework.run.news import RunNews
from jupiter.framework.run.ports import RunPorts
from jupiter.framework.run.run import Run
from jupiter.framework.run.segment import RunSegmentRepository
from jupiter.framework.run.service.record import output_key
from jupiter.framework.run.status import RunStatus
from jupiter.framework.run.summary import RunSummary

LOGGER = logging.getLogger(__name__)

# How long somebody can follow a run before they have to ask again.
_LASTS_SECONDS: Final[float] = 60
# How often to look at what is saved, which is where how far the run is comes from.
_BETWEEN_LOOKS_SECONDS: Final[float] = 1


@dataclass(frozen=True)
class _Saved:
    """What is saved of a run, at one moment."""

    run: Run
    commands: list[RunCommand]
    events: list[RunEvent]


class FollowRunService:
    """Following what happens in a run, from any server process.

    What is saved has all but the last seconds, and the bus has those. Whoever follows gets
    each event once and in order, wherever it came from, and however often they ask again.
    Only what an agent is writing at the moment can be missing, as all of it comes once it
    is finished.
    """

    _ports: Final[RunPorts]
    _codecs: Final[RealmCodecRegistry]
    _lasts_seconds: Final[float]
    _between_looks_seconds: Final[float]

    def __init__(
        self,
        ports: RunPorts,
        codecs: RealmCodecRegistry,
        lasts_seconds: float = _LASTS_SECONDS,
        between_looks_seconds: float = _BETWEEN_LOOKS_SECONDS,
    ) -> None:
        """Constructor."""
        self._ports = ports
        self._codecs = codecs
        self._lasts_seconds = lasts_seconds
        self._between_looks_seconds = between_looks_seconds

    async def follow(
        self, run_ref_id: EntityId, after: RunEventId | None
    ) -> AsyncGenerator[RunNews, None]:
        """What happened after an event, and then what happens, for a while.

        The first news comes at once, and has how far the run is. Whoever wants more when
        this ends asks again, unless the run is over.
        """
        until = time.monotonic() + self._lasts_seconds
        saved = await self._load(run_ref_id, after)
        looked = time.monotonic()
        last_version = None
        fresh: list[RunEvent] = []
        while True:
            events = _in_order(after, [*saved.events, *fresh])
            after = events[-1].event_id if events else after
            # How a worker is doing says the summary.
            events = [it for it in events if not isinstance(it.what, RunWorkerSign)]
            changed = saved.run.version != last_version
            last_version = saved.run.version
            if changed or events:
                yield RunNews(
                    run=RunSummary.of(saved.run) if changed else None,
                    commands=saved.commands if changed else None,
                    events=events,
                    through=after,
                )
            if saved.run.status == RunStatus.ENDED or time.monotonic() >= until:
                return
            fresh = await self._hear(run_ref_id, after)
            if not _goes_on_from(after, fresh) or (
                time.monotonic() - looked >= self._between_looks_seconds
            ):
                # Something in between may be saved, and not on the bus any more.
                saved = await self._load(run_ref_id, after)
                looked = time.monotonic()
            else:
                saved = _Saved(saved.run, saved.commands, [])

    async def load_output(self, run_ref_id: EntityId, event_id: RunEventId) -> str:
        """All of the output of a tool, of which the event only has the start."""
        try:
            content = await self._ports.need_object_store().load(
                output_key(run_ref_id, event_id)
            )
        except ObjectNotFoundError as err:
            raise InputValidationError("There is no more of this, or not yet") from err
        return content.decode()

    async def _hear(
        self, run_ref_id: EntityId, after: RunEventId | None
    ) -> list[RunEvent]:
        """What comes next on the bus, or nothing after a while."""
        try:
            return [
                event.in_short()
                for event in await self._ports.need_run_bus().published(
                    run_ref_id, after, self._between_looks_seconds
                )
            ]
        except RunBusError:
            LOGGER.warning("Could not hear what happens in run %s", run_ref_id)
            await asyncio.sleep(self._between_looks_seconds)
            return []

    async def _load(self, run_ref_id: EntityId, after: RunEventId | None) -> _Saved:
        """What is saved of a run, with what happened after an event."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            run = await uow.get_for(Run).load_by_id(run_ref_id)
            commands = await uow.get_for(RunCommand).find_all(run_ref_id)
            segments = await uow.get(RunSegmentRepository).find_after(run_ref_id, after)
        object_store = self._ports.need_object_store()
        files = [await object_store.load(segment.object_key) for segment in segments]
        return _Saved(
            run=run,
            commands=sorted(commands, key=lambda command: command.number),
            events=[
                self._codecs.db_decode(RunEvent, json.loads(line))
                for file in files
                for line in file.splitlines()
            ],
        )


def _in_order(after: RunEventId | None, events: list[RunEvent]) -> list[RunEvent]:
    """Each of some events once and in order, without those that came before."""
    by_id = {event.event_id: event for event in events}
    return [
        by_id[event_id]
        for event_id in sorted(by_id)
        if after is None or event_id > after
    ]


def _goes_on_from(after: RunEventId | None, events: list[RunEvent]) -> bool:
    """Whether nothing can be missing between an event and those on the bus after it."""
    if not events:
        return True
    first = events[0].event_id
    return (
        after is not None and first.epoch == after.epoch and first.seq == after.seq + 1
    )
