"""What looks after runs."""

import asyncio
import logging
import time
import uuid
from collections.abc import Awaitable, Callable, Mapping
from contextlib import suppress
from dataclasses import dataclass, field, replace
from typing import Final, TypeVar

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.trace_id import TraceId
from jupiter.framework.component_properties import ComponentProperties
from jupiter.framework.context import DomainContext
from jupiter.framework.object_store.object_store import ObjectNotFoundError
from jupiter.framework.realm.realm import RealmCodecRegistry
from jupiter.framework.run.agent.question import AgentQuestion
from jupiter.framework.run.agent_use_case import AnyAgentUseCase
from jupiter.framework.run.bus.bus import RunBusError
from jupiter.framework.run.command import RunCommand
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.keeper.host.host import RunHost
from jupiter.framework.run.keeper.pace import RunKeeperPace
from jupiter.framework.run.lease import RunLeaseRepository
from jupiter.framework.run.message.command_changed import RunCommandChanged
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.events_saved import RunEventsSaved
from jupiter.framework.run.message.input import RunInput
from jupiter.framework.run.message.turn_ended import RunTurnEnded
from jupiter.framework.run.message.worker_sign import RunWorkerSign
from jupiter.framework.run.message.worker_start import RunWorkerStart
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.run.ports import RunPorts
from jupiter.framework.run.run import Run, RunRepository
from jupiter.framework.run.segment import RunSegmentRepository
from jupiter.framework.run.service.record import RecordRunService, memory_key
from jupiter.framework.run.service.tell import TellRunService
from jupiter.framework.run.status import RunStatus
from jupiter.framework.time_provider import TimeProvider

LOGGER = logging.getLogger(__name__)

_DoneT = TypeVar("_DoneT")

# A file that is about this large is saved without waiting for more. In events, as most are
# a few hundred letters, and none is much more than ten thousand.
_MANY_EVENTS: Final[int] = 200


@dataclass
class _Watch:
    """What its keeper knows of a worker, which the next one finds out again."""

    # The last thing that it said, and when it last said anything.
    heard: RunEventId | None
    heard_at: float = field(default_factory=time.monotonic)
    # The number of a stop that the agent did not get to yet, and when that was first seen.
    stop: int | None = None
    stop_seen_at: float = 0


class RunKeeper:
    """What looks after runs: it starts their workers, and saves what those say.

    It has no state of its own, so it can stop at any moment, and the next one goes on from
    what is saved. There can also be several of it, as each run has one at a time.
    """

    _ports: Final[RunPorts]
    _codecs: Final[RealmCodecRegistry]
    _use_cases: Final[Mapping[str, type[AnyAgentUseCase]]]
    _record_run: Final[RecordRunService]
    _tell_run: Final[TellRunService]
    _host: Final[RunHost]
    _time_provider: Final[TimeProvider]
    _component_properties: Final[ComponentProperties]
    _most_at_work: Final[int]
    _pace: Final[RunKeeperPace]
    # What this one is known by to others.
    _name: Final[str]
    # The runs that this one looks after, and for how long it has them.
    _tasks: Final[dict[EntityId, asyncio.Task[None]]]

    def __init__(
        self,
        ports: RunPorts,
        codecs: RealmCodecRegistry,
        use_cases: Mapping[str, type[AnyAgentUseCase]],
        record_run: RecordRunService,
        host: RunHost,
        time_provider: TimeProvider,
        component_properties: ComponentProperties,
        *,
        most_at_work: int,
        pace: RunKeeperPace | None = None,
    ) -> None:
        """Constructor."""
        self._ports = ports
        self._codecs = codecs
        self._use_cases = use_cases
        self._record_run = record_run
        self._tell_run = TellRunService(ports)
        self._host = host
        self._time_provider = time_provider
        self._component_properties = component_properties
        self._most_at_work = most_at_work
        self._pace = pace or RunKeeperPace()
        self._name = str(uuid.uuid4())
        self._tasks = {}

    async def run(self) -> None:
        """Look after all runs, until this is cancelled."""
        cleaned_up_at: float | None = None
        try:
            while True:
                now = time.monotonic()
                if (
                    cleaned_up_at is None
                    or now - cleaned_up_at >= self._pace.between_cleanups
                ):
                    cleaned_up_at = now
                    await self._clean_up()
                try:
                    await self._look()
                except Exception:
                    LOGGER.exception("Could not look which runs there are")
                await asyncio.sleep(self._pace.between_looks)
        finally:
            await self._close()

    async def _clean_up(self) -> None:
        """Stop the workers that no run has any more, such as those of one that was deleted."""
        try:
            # A run has its worker before that starts, so all of these are known.
            for run_ref_id, epoch in await self._host.find_all():
                async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
                    run = await uow.get(RunRepository).load_optional_by_id(run_ref_id)
                if run is None or not run.has_worker or run.epoch != epoch:
                    LOGGER.warning(
                        "Worker %s of run %s was left behind", epoch, run_ref_id
                    )
                    await self._host.stop(run_ref_id, epoch)
        except Exception:
            LOGGER.exception("Could not look for workers that were left behind")

    async def _look(self) -> None:
        """Look after all runs that nobody else does, those that wait the longest first."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            runs = await uow.get(RunRepository).find_to_look_after()
        for run in runs:
            if run.ref_id in self._tasks or not await self._take(run.ref_id):
                continue
            try:
                await self._take_on(run)
            except Exception:
                # The others need not wait for this one.
                LOGGER.exception("Could not take on run %s", run.ref_id)

    async def _take_on(self, run: Run) -> None:
        """Look after a run from now on, if it has a worker or there is room for one more."""
        start = None
        if not run.has_worker:
            start = await self._tell_run.give_to_worker(
                self._ctx(), run.ref_id, self._most_at_work
            )
            if start is None:
                await self._give_back(run.ref_id)
                return
        self._tasks[run.ref_id] = asyncio.create_task(
            self._look_after(run.ref_id, start)
        )

    async def _look_after(
        self, run_ref_id: EntityId, start: RunWorkerStart | None
    ) -> None:
        """Look after one run, for as long as it has a worker."""
        working = asyncio.create_task(self._work_on(run_ref_id, start))
        try:
            while not working.done():
                await asyncio.wait([working], timeout=self._pace.lease / 3)
                if not working.done() and not await self._take(run_ref_id):
                    LOGGER.warning("Somebody else looks after run %s now", run_ref_id)
                    return
            await working
            await self._give_back(run_ref_id)
        except Exception:
            LOGGER.exception("Could not look after run %s", run_ref_id)
            # Nobody else would do better right away.
            await asyncio.sleep(self._pace.before_retry)
        finally:
            working.cancel()
            await asyncio.gather(working, return_exceptions=True)
            del self._tasks[run_ref_id]

    async def _work_on(
        self, run_ref_id: EntityId, start: RunWorkerStart | None
    ) -> None:
        """Start a worker if the run got one just now, and save all that it says."""
        if start is not None:
            try:
                await self._tell(
                    run_ref_id, RunInput(await self._equip(run_ref_id, start))
                )
                access = await self._insist(
                    run_ref_id, lambda: self._ports.need_run_bus().let_in(run_ref_id)
                )
                await self._host.start(run_ref_id, start.epoch, access)
            except Exception as err:
                await self._record_run.lose_worker(
                    self._ctx(), run_ref_id, problem=str(err) or repr(err)
                )
                raise
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            run = await uow.get(RunRepository).load_by_id(run_ref_id)
            watch = _Watch(await uow.get(RunSegmentRepository).find_last(run_ref_id))
        checked = time.monotonic()
        while run.has_worker:
            if events := await self._hear(run_ref_id, watch):
                run = await self._save(run, events)
            if time.monotonic() - checked < self._pace.between_checks:
                continue
            checked = time.monotonic()
            run = await self._check(run, watch)
        await self._ports.need_run_bus().remove(run_ref_id)

    async def _equip(
        self, run_ref_id: EntityId, start: RunWorkerStart
    ) -> RunWorkerStart:
        """Add what its use case has for a worker, and what the agent remembers."""
        use_case = self._use_cases[start.use_case]
        brief = await use_case.equip(
            self._ports, start.brief.unpack(self._codecs, use_case.brief_type())
        )
        memory = None
        with suppress(ObjectNotFoundError):
            memory = await self._ports.need_object_store().load(memory_key(run_ref_id))
        return replace(
            start,
            brief=RunPayload.pack(self._codecs, brief),
            memory=None if memory is None else memory.decode(),
        )

    async def _hear(self, run_ref_id: EntityId, watch: _Watch) -> list[RunEvent]:
        """What the worker says next, as much as is worth a file, or nothing for now."""
        events: list[RunEvent] = []
        until = time.monotonic() + self._pace.until_saved
        while (left := until - time.monotonic()) > 0:
            try:
                more = await self._ports.need_run_bus().published(
                    run_ref_id, watch.heard, left
                )
            except RunBusError:
                LOGGER.warning("Could not hear the worker of run %s", run_ref_id)
                await asyncio.sleep(self._pace.before_retry)
                # That it is not heard is not because of it.
                watch.heard_at = time.monotonic()
                continue
            if more:
                events += more
                watch.heard = more[-1].event_id
                watch.heard_at = time.monotonic()
            if len(events) >= _MANY_EVENTS or any(map(_is_urgent, events)):
                break
        return events

    async def _save(self, run: Run, events: list[RunEvent]) -> Run:
        """Save what the worker said, and tell it so."""
        if any(event.is_kept or _is_urgent(event) for event in events):
            run = await self._record_run.record(self._ctx(), run.ref_id, events)
        through = events[-1].event_id
        await self._tell(run.ref_id, RunInput(RunEventsSaved(through)))
        try:
            await self._ports.need_run_bus().forget_published(run.ref_id, through)
        except RunBusError:
            # It is only there for longer.
            LOGGER.warning("Could not clean up after run %s", run.ref_id)
        return run

    async def _check(self, run: Run, watch: _Watch) -> Run:
        """Make sure that a run has a worker, and that this knows all it was told."""
        problem = None
        if time.monotonic() - watch.heard_at > self._pace.until_silent:
            problem = "The agent did not answer any more"
        elif await self._ignores_a_stop(run.ref_id, watch):
            problem = "The agent did not stop when it was told to"
        if problem is not None or run.status == RunStatus.ENDED:
            await self._host.stop(run.ref_id, run.epoch)
        if await self._host.is_there(run.ref_id, run.epoch):
            # If the bus is not there, the next time is early enough.
            with suppress(RunBusError):
                await self._ports.need_run_bus().keep_in(run.ref_id)
            await self._tell_run.send(run.ref_id)
            async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
                return await uow.get(RunRepository).load_by_id(run.ref_id)
        # It can have said something just before.
        if last_words := await self._hear(run.ref_id, watch):
            run = await self._save(run, last_words)
        if not run.has_worker:
            return run
        problem = problem or "What the agent runs in stopped"
        LOGGER.warning("The worker of run %s is gone: %s", run.ref_id, problem)
        return await self._record_run.lose_worker(
            self._ctx(), run.ref_id, problem=problem
        )

    async def _ignores_a_stop(self, run_ref_id: EntityId, watch: _Watch) -> bool:
        """Whether the agent had long enough to stop, and did not."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            commands = await uow.get_for(RunCommand).find_all(run_ref_id)
        stops = [
            command.number
            for command in commands
            if command.kind == RunCommandKind.STOP and command.status.is_open
        ]
        first = min(stops, default=None)
        if first != watch.stop:
            watch.stop, watch.stop_seen_at = first, time.monotonic()
        return (
            first is not None
            and time.monotonic() - watch.stop_seen_at > self._pace.until_stopped
        )

    async def _tell(self, run_ref_id: EntityId, message: RunInput) -> None:
        """Tell the worker something that nobody else would."""
        await self._insist(
            run_ref_id,
            lambda: self._ports.need_run_bus().tell_worker(run_ref_id, message),
        )

    async def _insist(
        self, run_ref_id: EntityId, do: Callable[[], Awaitable[_DoneT]]
    ) -> _DoneT:
        """Do something that has to be done for a worker, however long it takes."""
        while True:
            try:
                return await do()
            except RunBusError:
                LOGGER.warning("Could not tell the worker of run %s", run_ref_id)
                await asyncio.sleep(self._pace.before_retry)

    async def _close(self) -> None:
        """Stop, and leave all runs so that the next one can go on with them at once."""
        run_ref_ids = list(self._tasks)
        tasks = list(self._tasks.values())
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        await self._host.close()
        for run_ref_id in run_ref_ids:
            async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
                run = await uow.get(RunRepository).load_by_id(run_ref_id)
            if run.has_worker and not await self._host.is_there(run_ref_id, run.epoch):
                await self._record_run.lose_worker(
                    self._ctx(), run_ref_id, on_purpose=True
                )
            await self._give_back(run_ref_id)

    async def _take(self, run_ref_id: EntityId) -> bool:
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            return await uow.get(RunLeaseRepository).take(
                run_ref_id, self._name, self._pace.lease
            )

    async def _give_back(self, run_ref_id: EntityId) -> None:
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            await uow.get(RunLeaseRepository).give_back(run_ref_id, self._name)

    def _ctx(self) -> DomainContext:
        return DomainContext.build_with_no_context_str(
            self._component_properties,
            TraceId.new(),
            self._time_provider.get_current_time(),
        )


def _is_urgent(event: RunEvent) -> bool:
    """Whether others wait for this to be saved, as it says how far the run is."""
    match event.what:
        case RunTurnEnded() | AgentQuestion() | RunCommandChanged():
            return True
        case RunWorkerSign(leaving=leaving):
            return leaving
        case _:
            return False
