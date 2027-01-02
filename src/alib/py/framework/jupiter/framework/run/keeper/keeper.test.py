"""Tests for what looks after runs, with an agent that only pretends."""

import asyncio
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from dataclasses import replace
from itertools import chain
from pathlib import Path
from typing import Any, Final
from unittest.mock import Mock

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.agent.impl import pretend
from jupiter.framework.run.agent.impl.pretend import PretendAgent
from jupiter.framework.run.agent.question import AgentQuestion
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.agent.writing import AgentWriting
from jupiter.framework.run.agent_use_case import find_agent_use_cases
from jupiter.framework.run.bus.access import RunBusAccess
from jupiter.framework.run.bus.bus import RunBusError
from jupiter.framework.run.bus.impl.in_memory import InMemoryRunBus
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.run.keeper.host.host import RunHost
from jupiter.framework.run.keeper.keeper import RunKeeper
from jupiter.framework.run.keeper.pace import RunKeeperPace
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.turn_ended import RunTurnEnded
from jupiter.framework.run.message.worker_sign import RunWorkerSign
from jupiter.framework.run.run import Run
from jupiter.framework.run.service.follow import FollowRunService
from jupiter.framework.run.status import RunStatus
from jupiter.framework.testing import sample_run_world
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from jupiter.framework.testing.sample.book import Book
from jupiter.framework.testing.sample_context import (
    SampleComponentProperties,
    sample_ctx,
)
from jupiter.framework.testing.sample_run_host import QUICK_WORKER, SampleRunHost
from jupiter.framework.testing.sample_run_world import (
    BUS_KINDS,
    BusKind,
    SampleRunWorld,
    run_bus,
    run_codecs,
)
from jupiter.framework.testing.sample_world import AnySampleWorld
from jupiter.framework.time_provider import CronRunTimeProvider

QUICK: Final[RunKeeperPace] = RunKeeperPace(
    between_looks=0.01,
    lease=0.3,
    until_saved=0.05,
    between_checks=0.1,
    before_retry=0.01,
)
START, SAY, ANSWER, STOP = RunCommandKind
# What is told to do something slowly takes about a second, or is not done before it is stopped.
SLOW: Final[PretendAgent] = PretendAgent(pause_seconds=0.05)
AT_WORK: Final[PretendAgent] = PretendAgent(pause_seconds=600)


@pytest.fixture()
async def world(sample_world: AnySampleWorld, tmp_path: Path) -> SampleRunWorld:
    """The sample domain, with runs."""
    return SampleRunWorld.on(sample_world, InMemoryRunBus(run_codecs()), tmp_path)


@pytest.fixture()
async def host(world: SampleRunWorld, tmp_path: Path) -> AsyncIterator[SampleRunHost]:
    """Where the workers are. They are stopped after the test."""
    folder = tmp_path / "workers"
    folder.mkdir()
    host = SampleRunHost(world.bus, folder)
    yield host
    await host.stop_all()


@asynccontextmanager
async def keeping(
    world: SampleRunWorld,
    host: RunHost,
    most_at_work: int = 10,
    pace: RunKeeperPace = QUICK,
) -> AsyncIterator[asyncio.Task[None]]:
    """Look after all runs during the block. It is not done by itself."""
    keeper = RunKeeper(
        world.ports,
        run_codecs(),
        find_agent_use_cases(sample_run_world),
        world.record_run(),
        host,
        CronRunTimeProvider(),
        SampleComponentProperties(),
        most_at_work=most_at_work,
        pace=pace,
    )
    task = asyncio.create_task(keeper.run())
    try:
        async with asyncio.timeout(20):
            yield task
    finally:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)


async def until(such: Callable[[], Awaitable[bool]]) -> None:
    """Wait for something to be so."""
    while not await such():
        await asyncio.sleep(0.005)


async def until_it_is(
    world: SampleRunWorld,
    run_ref_id: EntityId,
    status: RunStatus,
    has_worker: bool | None = None,
) -> Run:
    """Wait for a run to be that far."""

    async def is_it() -> bool:
        run = await world.load_run(run_ref_id)
        return run.status == status and has_worker in (None, run.has_worker)

    await until(is_it)
    return await world.load_run(run_ref_id)


async def saved_events(world: SampleRunWorld, run_ref_id: EntityId) -> list[RunEvent]:
    """All that is saved of what happened."""
    service = FollowRunService(world.ports, run_codecs(), lasts_seconds=0)
    return [
        e
        async for news in service.follow(run_ref_id, None, EntityId("7"))
        for e in news.events
    ]


def texts(events: list[RunEvent]) -> list[str]:
    """What the agent said in there."""
    return [event.what.text for event in events if isinstance(event.what, AgentSaid)]


def turns(events: list[RunEvent]) -> int:
    """How often the agent was done."""
    return sum(isinstance(event.what, RunTurnEnded) for event in events)


async def test_a_run_gets_done_while_nobody_waits_for_it(
    world: SampleRunWorld, host: SampleRunHost
) -> None:
    """Its worker leaves when there is nothing more to do, and nothing is left on the bus."""
    async with keeping(world, host):
        run_ref_id = await world.start_review("be kind")
        run = await until_it_is(world, run_ref_id, RunStatus.IDLE, has_worker=False)

        async def is_empty() -> bool:
            return await world.bus.last_published(run_ref_id) is None

        await until(is_empty)

    assert (run.epoch, run.cost_usd) == (1, 0.01)
    assert [c.status for c in await world.load_commands(run_ref_id)] == [
        RunCommandStatus.DONE
    ]
    events = await saved_events(world, run_ref_id)
    assert texts(events)[0] == "I will only pretend to do this."
    assert texts(events)[-1] == "It is in PRETEND.md now."
    assert turns(events) == 1
    assert host.started == [(run_ref_id, 1)]


async def test_a_run_goes_on_with_a_new_worker(
    world: SampleRunWorld, host: SampleRunHost
) -> None:
    """In the same conversation, once somebody says something."""
    async with keeping(world, host):
        run_ref_id = await world.start_review()
        await until_it_is(world, run_ref_id, RunStatus.IDLE, has_worker=False)
        await world.tell(run_ref_id, SAY, "One more thing")
        run = await until_it_is(world, run_ref_id, RunStatus.IDLE)

    assert (run.epoch, run.cost_usd) == (2, 0.02)
    assert "I will go on." in texts(await saved_events(world, run_ref_id))


async def test_a_question_can_be_answered(
    world: SampleRunWorld, host: SampleRunHost
) -> None:
    """The run says that there is one. The worker waits long enough for this to be slow."""
    patient = SampleRunHost(world.bus, host.folder, replace(QUICK_WORKER, idle=60))
    async with keeping(world, patient):
        run_ref_id = await world.start_review("question")
        await until_it_is(world, run_ref_id, RunStatus.ASKING)
        [question] = [
            event.what
            for event in await saved_events(world, run_ref_id)
            if isinstance(event.what, AgentQuestion)
        ]
        await world.tell(run_ref_id, ANSWER, "Red", question.question_id)
        await until_it_is(world, run_ref_id, RunStatus.IDLE)

    said = texts(await saved_events(world, run_ref_id))
    assert "It will be this color: Red" in said
    await patient.stop_all()


async def test_a_run_can_be_stopped(world: SampleRunWorld, host: SampleRunHost) -> None:
    """While the agent works."""
    host.agent = AT_WORK
    async with keeping(world, host):
        run_ref_id = await world.start_review("slowly")
        await until_it_is(world, run_ref_id, RunStatus.WORKING)
        await world.tell(run_ref_id, STOP)
        await until_it_is(world, run_ref_id, RunStatus.STOPPED)

    assert "It is in PRETEND.md now." not in texts(
        await saved_events(world, run_ref_id)
    )


@pytest.mark.parametrize("kind", BUS_KINDS)
async def test_whoever_follows_can_go_from_one_server_to_the_other(
    sample_world: AnySampleWorld, tmp_path: Path, kind: BusKind
) -> None:
    """They miss nothing and get nothing twice, however often they lose the connection."""
    async with run_bus(kind) as bus:
        world = SampleRunWorld.on(sample_world, bus, tmp_path)
        host = SampleRunHost(bus, tmp_path)
        host.agent = SLOW
        servers = [
            FollowRunService(world.ports, run_codecs(), lasts_seconds, 0.02)
            for lasts_seconds in (0.03, 0.05)
        ]
        heard: list[RunEvent] = []
        visits = 0
        after: RunEventId | None = None
        async with keeping(world, host):
            run_ref_id = await world.start_review("slowly")
            while not turns(heard):
                async for news in servers[visits % 2].follow(
                    run_ref_id, after, EntityId("7")
                ):
                    heard += news.events
                    after = news.through
                visits += 1
            await until_it_is(world, run_ref_id, RunStatus.IDLE, has_worker=False)
        await host.stop_all()

        kept = await saved_events(world, run_ref_id)

    assert visits > 2
    ids = [event.event_id for event in heard]
    assert ids == sorted(set(ids))
    assert [event for event in heard if event.is_kept] == kept
    assert any(isinstance(event.what, AgentWriting) for event in heard)


async def test_another_one_goes_on_if_the_first_one_stops(
    world: SampleRunWorld, host: SampleRunHost
) -> None:
    """The worker does not notice, and nothing is lost or saved twice."""
    host.agent = SLOW
    async with keeping(world, host):
        run_ref_id = await world.start_review("slowly")
        await until_it_is(world, run_ref_id, RunStatus.WORKING)
    async with keeping(world, host):
        await until_it_is(world, run_ref_id, RunStatus.IDLE)

    assert host.started == [(run_ref_id, 1)]
    events = await saved_events(world, run_ref_id)
    assert turns(events) == 1
    assert sum("Think" in text for text in texts(events)) == 0
    assert len({event.event_id for event in events}) == len(events)


async def test_several_share_the_runs(
    world: SampleRunWorld, host: SampleRunHost
) -> None:
    """Each run has one at a time, and one worker."""
    async with keeping(world, host), keeping(world, host):
        run_ref_ids = [await world.start_review(f"Number {at}") for at in range(4)]
        for run_ref_id in run_ref_ids:
            await until_it_is(world, run_ref_id, RunStatus.IDLE)

    assert sorted(host.started, key=str) == [(it, 1) for it in run_ref_ids]
    for run_ref_id in run_ref_ids:
        assert turns(await saved_events(world, run_ref_id)) == 1


async def test_there_are_only_so_many_at_work_at_once(
    world: SampleRunWorld, host: SampleRunHost
) -> None:
    """The next one starts when one is done, also if that one's worker is still there."""
    slow_to_leave = SampleRunHost(
        world.bus, host.folder, replace(QUICK_WORKER, idle=60)
    )
    slow_to_leave.agent = AT_WORK
    first, second = [await world.start_review("slowly") for _ in range(2)]
    async with keeping(world, slow_to_leave, most_at_work=1):
        await until_it_is(world, first, RunStatus.WORKING)
        await asyncio.sleep(0.05)
        assert slow_to_leave.started == [(first, 1)]

        await world.tell(first, STOP)
        await until_it_is(world, second, RunStatus.WORKING)
        assert (await world.load_run(first)).has_worker
    await slow_to_leave.stop_all()


async def test_a_worker_that_is_gone_is_replaced(
    world: SampleRunWorld, host: SampleRunHost
) -> None:
    """The next one does it again."""
    quick = host.agent
    host.agent = AT_WORK
    async with keeping(world, host):
        run_ref_id = await world.start_review("slowly")
        await until_it_is(world, run_ref_id, RunStatus.WORKING)
        host.agent = quick
        await host.stop_all()
        run = await until_it_is(world, run_ref_id, RunStatus.IDLE)

    assert run.epoch == 2
    assert turns(await saved_events(world, run_ref_id)) == 1


async def test_a_run_whose_workers_are_gone_all_the_time_fails(
    world: SampleRunWorld, host: SampleRunHost
) -> None:
    """A third one would not do better."""
    host.loses_workers = True
    async with keeping(world, host):
        run_ref_id = await world.start_review()
        await until_it_is(world, run_ref_id, RunStatus.FAILED)
        await asyncio.sleep(0.05)

    assert host.started == [(run_ref_id, 1), (run_ref_id, 2)]


class HostOfSilentWorkers(SampleRunHost):
    """One whose workers are there, and never say anything."""

    how_many: int = 1

    async def start(
        self, run_ref_id: EntityId, epoch: int, access: RunBusAccess
    ) -> None:
        """Start one, which works as it should after those that are silent."""
        if len(self.started) >= self.how_many:
            await super().start(run_ref_id, epoch, access)
            return
        self.started.append((run_ref_id, epoch))
        self._workers[(run_ref_id, epoch)] = asyncio.create_task(asyncio.sleep(1000))


async def test_a_worker_that_went_silent_is_replaced(
    world: SampleRunWorld, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """It is stopped first. Most often the next one does better."""
    host = HostOfSilentWorkers(world.bus, tmp_path)
    async with keeping(world, host, pace=replace(QUICK, until_silent=1)):
        run_ref_id = await world.start_review()
        run = await until_it_is(world, run_ref_id, RunStatus.IDLE)

    assert host.started == [(run_ref_id, 1), (run_ref_id, 2)]
    assert not await host.is_there(run_ref_id, 1)
    assert run.problem is None
    assert "is gone: The agent did not answer any more" in caplog.text
    await host.stop_all()


async def test_a_run_whose_workers_go_silent_all_the_time_fails(
    world: SampleRunWorld, tmp_path: Path
) -> None:
    """A third one would not do better."""
    host = HostOfSilentWorkers(world.bus, tmp_path)
    host.how_many = 2
    async with keeping(world, host, pace=replace(QUICK, until_silent=0.1)):
        run_ref_id = await world.start_review()
        run = await until_it_is(world, run_ref_id, RunStatus.FAILED)

    assert run.problem == "The agent did not answer any more"
    assert await host.find_all() == []


async def test_a_worker_is_not_silent_because_nobody_can_hear_it(
    world: SampleRunWorld, host: SampleRunHost, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The bus was gone for longer than it may be silent for."""
    works = world.bus.published
    down_until = asyncio.get_running_loop().time() + 1.5

    async def published(*args: Any) -> list[RunEvent]:
        if asyncio.get_running_loop().time() < down_until:
            raise RunBusError("Cannot reach it")
        return await works(*args)

    monkeypatch.setattr(world.bus, "published", published)
    async with keeping(world, host, pace=replace(QUICK, until_silent=1)):
        run_ref_id = await world.start_review()
        await until_it_is(world, run_ref_id, RunStatus.IDLE)

    assert host.started == [(run_ref_id, 1)]


async def test_an_agent_that_ignores_a_stop_is_stopped_with_its_worker(
    world: SampleRunWorld, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """That is what somebody wanted. They can still say how to go on."""

    async def ignore(_: object) -> None:
        """Go on."""

    monkeypatch.setattr(pretend._PretendConversation, "interrupt", ignore)
    host = SampleRunHost(world.bus, tmp_path, agent=AT_WORK)
    async with keeping(world, host, pace=replace(QUICK, until_stopped=0.3)):
        run_ref_id = await world.start_review()
        await until_it_is(world, run_ref_id, RunStatus.WORKING)
        await world.tell(run_ref_id, STOP)
        run = await until_it_is(world, run_ref_id, RunStatus.STOPPED, has_worker=False)

        assert (run.problem, run.lost_worker_count) == (None, 0)
        assert await host.find_all() == []
        assert [c.status for c in await world.load_commands(run_ref_id)] == [
            RunCommandStatus.DROPPED,
            RunCommandStatus.DONE,
        ]
        await world.tell(run_ref_id, SAY, "Like this")
        await until_it_is(world, run_ref_id, RunStatus.WORKING)
    await host.stop_all()


async def test_workers_that_no_run_has_any_more_are_stopped(
    world: SampleRunWorld, host: SampleRunHost, caplog: pytest.LogCaptureFixture
) -> None:
    """Of a run that is deleted, and one that another worker took over from."""
    access = RunBusAccess("somebody", "")
    deleted = EntityId("999")
    host.agent = SLOW
    await host.start(deleted, 1, access)
    async with keeping(world, host, pace=replace(QUICK, between_cleanups=0.05)):

        async def is_none_left_behind() -> bool:
            return not {(deleted, 1), (run_ref_id, 0)} & set(await host.find_all())

        run_ref_id = await world.start_review("slowly")
        await until_it_is(world, run_ref_id, RunStatus.WORKING)
        await host.start(run_ref_id, 0, access)
        await until(is_none_left_behind)
        await until_it_is(world, run_ref_id, RunStatus.IDLE, has_worker=False)

    assert f"Worker 1 of run {deleted} was left behind" in caplog.text
    assert f"Worker 0 of run {run_ref_id} was left behind" in caplog.text
    assert (await world.load_run(run_ref_id)).epoch == 1


async def test_runs_go_on_if_that_cannot_be_looked_for(
    world: SampleRunWorld,
    host: SampleRunHost,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Those can wait for the next time."""

    async def fail() -> None:
        raise OSError("Cannot reach it")

    monkeypatch.setattr(host, "find_all", fail)
    async with keeping(world, host):
        run_ref_id = await world.start_review()
        await until_it_is(world, run_ref_id, RunStatus.IDLE)

    assert "Could not look for workers that were left behind" in caplog.text


class HostOfThisProgram(SampleRunHost):
    """One whose workers stop with what looks after them."""

    async def close(self) -> None:
        """Stop all of them."""
        await self.stop_all()


async def test_what_a_worker_said_last_counts_also_if_it_is_gone(
    world: SampleRunWorld, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """It says goodbye just before it is not there any more."""

    class HostOfOneThatLeaves(SampleRunHost):
        """A place where a worker is gone at once, and says so only when it is looked for."""

        async def is_there(self, run_ref_id: EntityId, epoch: int) -> bool:
            """Whether it is there, which it is not."""
            leaves = RunEvent(
                RunEventId(epoch, 1),
                DEFAULT_TEST_TIME,
                RunWorkerSign(leaving=True),
            )
            await self._bus.publish(run_ref_id, [leaves])
            return await super().is_there(run_ref_id, epoch)

    # The last thing that is done for a worker that left.
    is_over = asyncio.Event()
    remove = world.bus.remove

    async def remove_and_say_so(run_ref_id: EntityId) -> None:
        await remove(run_ref_id)
        is_over.set()

    monkeypatch.setattr(world.bus, "remove", remove_and_say_so)
    host = HostOfOneThatLeaves(world.bus, tmp_path)
    host.loses_workers = True
    async with keeping(world, host):
        run_ref_id = await world.start_review()
        await is_over.wait()

    run = await world.load_run(run_ref_id)
    assert (run.has_worker, run.lost_worker_count) == (False, 0)


async def test_runs_wait_for_the_next_one_if_their_workers_stop_with_this_one(
    world: SampleRunWorld, tmp_path: Path
) -> None:
    """That is nothing that went wrong with them, however often it happens."""
    workers = HostOfThisProgram(world.bus, tmp_path)
    workers.agent = AT_WORK
    run_ref_id = await world.start_review("slowly")
    for epoch in range(1, 4):
        async with keeping(world, workers):
            await until_it_is(world, run_ref_id, RunStatus.WORKING)
        run = await world.load_run(run_ref_id)
        assert (run.status, run.has_worker) == (RunStatus.QUEUED, False)
        assert (run.epoch, run.lost_worker_count) == (epoch, 0)


async def test_the_worker_of_a_run_that_is_over_is_stopped(
    world: SampleRunWorld, host: SampleRunHost
) -> None:
    """Nobody needs what it does."""
    host.agent = AT_WORK
    async with keeping(world, host):
        run_ref_id = await world.start_review("slowly")
        await until_it_is(world, run_ref_id, RunStatus.WORKING)
        async with world.sample.uow() as uow:
            run = await uow.get_for(Run).load_by_id(run_ref_id)
            await uow.get_for(Run).save(run.end(sample_ctx()))
        await until_it_is(world, run_ref_id, RunStatus.ENDED, has_worker=False)

    assert not await host.is_there(run_ref_id, 1)


async def test_a_bus_that_is_not_there_for_a_while_is_no_problem(
    world: SampleRunWorld,
    host: SampleRunHost,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Everything that goes through it is tried again."""
    for name in ("let_in", "keep_in", "tell_worker", "published", "forget_published"):
        fail_some(monkeypatch, world, name)

    async with keeping(world, host):
        run_ref_id = await world.start_review()
        await until_it_is(world, run_ref_id, RunStatus.IDLE, has_worker=False)

    assert turns(await saved_events(world, run_ref_id)) == 1
    for warning in ("hear the worker of", "tell the worker of", "clean up after"):
        assert f"Could not {warning} run {run_ref_id}" in caplog.text


def fail_some(
    monkeypatch: pytest.MonkeyPatch, world: SampleRunWorld, name: str
) -> None:
    """Have every other call of the bus fail."""
    works = getattr(world.bus, name)
    calls = 0

    async def sometimes(*args: object) -> object:
        nonlocal calls
        calls += 1
        if calls % 2:
            raise RunBusError("Cannot reach it")
        return await works(*args)

    monkeypatch.setattr(world.bus, name, sometimes)


async def test_a_run_that_is_broken_does_not_keep_others_waiting(
    world: SampleRunWorld, host: SampleRunHost, caplog: pytest.LogCaptureFixture
) -> None:
    """It waits for longer than they do."""
    async with world.sample.uow() as uow:
        broken = await uow.get_for(Run).create(Run.new_run(sample_ctx(), "Nothing", 1))

    async with keeping(world, host):
        run_ref_id = await world.start_review()
        await until_it_is(world, run_ref_id, RunStatus.IDLE)

    assert f"Could not take on run {broken.ref_id}" in caplog.text


async def test_it_goes_on_after_something_went_wrong(
    world: SampleRunWorld,
    host: SampleRunHost,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Here the database was gone for a moment, and then no worker could be started."""
    database = Mock(wraps=world.sample.storage_engine)
    works = world.sample.storage_engine.get_unit_of_work
    database.get_unit_of_work.side_effect = chain(
        [OSError("Cannot reach the database")], iter(works, None)
    )
    ports = replace(world.ports, domain_storage_engine=database)
    start = host.start

    async def no_room(*_: object) -> None:
        monkeypatch.setattr(host, "start", start)
        raise OSError("No space left")

    run_ref_id = await world.start_review()
    monkeypatch.setattr(host, "start", no_room)

    async with keeping(replace(world, ports=ports), host):
        run = await until_it_is(world, run_ref_id, RunStatus.IDLE)

    assert run.epoch == 2
    assert "Could not look which runs there are" in caplog.text
    assert f"Could not look after run {run_ref_id}" in caplog.text


async def test_it_lets_go_of_a_run_that_somebody_else_has(
    world: SampleRunWorld,
    host: SampleRunHost,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """It could not say in time that it is still there."""
    host.agent = SLOW
    async with keeping(world, host):
        run_ref_id = await world.start_review("slowly")
        await until_it_is(world, run_ref_id, RunStatus.WORKING)
        async with world.sample.connection.sql_engine.begin() as conn:
            await conn.exec_driver_sql("UPDATE run_lease SET keeper = 'another one'")

        async def is_noticed() -> bool:
            return f"Somebody else looks after run {run_ref_id} now" in caplog.text

        await until(is_noticed)
        # The other one never says anything, so this one gets it back.
        await until_it_is(world, run_ref_id, RunStatus.IDLE)

    assert turns(await saved_events(world, run_ref_id)) == 1


async def test_each_worker_gets_what_there_is_when_it_starts(
    world: SampleRunWorld, host: SampleRunHost
) -> None:
    """What the first one did is taken over by the time that the second one starts."""
    book = await world.sample.new_book(await world.sample.new_shelf())
    async with keeping(world, host):
        run_ref_id = await world.review(book.ref_id, "slowly")
        await until_it_is(world, run_ref_id, RunStatus.IDLE, has_worker=False)
        await world.tell(run_ref_id, SAY, "Go on")
        await until_it_is(world, run_ref_id, RunStatus.IDLE, has_worker=False)

    folders = sorted(
        host.folder.iterdir(), key=lambda it: (it / "book.txt").stat().st_mtime_ns
    )
    assert [(it / "book.txt").read_text() for it in folders] == [
        f"The book is called {book.name}. ",
        "The book is called slowly. ",
    ]


async def test_a_run_fails_if_there_is_nothing_to_start_a_worker_with(
    world: SampleRunWorld, host: SampleRunHost, caplog: pytest.LogCaptureFixture
) -> None:
    """It says why, after it was tried again."""
    book = await world.sample.new_book(await world.sample.new_shelf())
    run_ref_id = await world.review(book.ref_id, "be kind")
    async with world.sample.uow() as uow:
        await uow.get_for(Book).remove(sample_ctx(), book.ref_id)

    async with keeping(world, host):
        run = await until_it_is(world, run_ref_id, RunStatus.FAILED, has_worker=False)

    assert run.epoch == 2
    assert run.problem is not None
    assert str(book.ref_id) in run.problem
    assert host.started == []
    assert f"Could not look after run {run_ref_id}" in caplog.text
