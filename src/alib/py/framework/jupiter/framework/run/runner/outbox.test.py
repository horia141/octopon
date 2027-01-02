"""Tests for what a worker says."""

import asyncio
import logging
from collections.abc import AsyncIterator, Sequence
from contextlib import asynccontextmanager

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.agent.writing import AgentWriting
from jupiter.framework.run.bus.bus import RunBusError
from jupiter.framework.run.bus.impl.in_memory import InMemoryRunBus
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.worker_sign import RunWorkerSign
from jupiter.framework.run.runner.outbox import RunOutbox
from jupiter.framework.run.runner.pace import RunPace
from jupiter.framework.testing.fixed_time_provider import FixedTimeProvider
from jupiter.framework.testing.sample_run_world import run_codecs

RUN = EntityId("1")
QUICK = RunPace(
    between_batches=0.01, between_signs=0.05, until_saved=0.05, before_retry=0.01
)


class FlakyBus(InMemoryRunBus):
    """A bus that cannot be reached when a test says so."""

    is_there = True

    async def publish(self, run_ref_id: EntityId, events: Sequence[RunEvent]) -> None:
        """Say what happened, if it is there."""
        if not self.is_there:
            raise RunBusError("Cannot reach it")
        await super().publish(run_ref_id, events)


@pytest.fixture()
def bus() -> FlakyBus:
    """A bus with nothing in it."""
    return FlakyBus(run_codecs())


@pytest.fixture()
def outbox(bus: FlakyBus) -> RunOutbox:
    """What the second worker of a run says."""
    return RunOutbox(bus, RUN, 2, FixedTimeProvider(), QUICK)


@asynccontextmanager
async def sending(outbox: RunOutbox) -> AsyncIterator[None]:
    """All the while, it sends what there is to say."""
    task = asyncio.create_task(outbox.keep_sending())
    try:
        yield
    finally:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)


async def published(bus: InMemoryRunBus) -> list[tuple[str, str]]:
    """What is there, each with its id."""
    return [
        (str(event.event_id), event.what.text)
        for event in await bus.published(RUN, None, 0)
        if isinstance(event.what, AgentSaid | AgentWriting)
    ]


async def test_what_it_says_is_numbered(bus: FlakyBus, outbox: RunOutbox) -> None:
    """With the epoch of the worker."""
    outbox.put(AgentSaid("One"))
    outbox.put(AgentSaid("Two"))
    await outbox.send()

    assert await published(bus) == [("2-1", "One"), ("2-2", "Two")]


async def test_what_the_agent_writes_goes_together(
    bus: FlakyBus, outbox: RunOutbox
) -> None:
    """Until it is sent, or something else comes in between."""
    for word in ("Once ", "upon "):
        outbox.put(AgentWriting(word))
    await outbox.send()
    for word in ("a ", "time"):
        outbox.put(AgentWriting(word))
    outbox.put(AgentSaid("Once upon a time"))
    outbox.put(AgentWriting("There"))
    await outbox.send()

    assert await published(bus) == [
        ("2-1", "Once upon "),
        ("2-2", "a time"),
        ("2-3", "Once upon a time"),
        ("2-4", "There"),
    ]


async def test_it_says_again_what_got_lost(bus: FlakyBus, outbox: RunOutbox) -> None:
    """Before anything new, and only what is worth it and was not saved."""
    outbox.put(AgentSaid("Saved"))
    outbox.put(AgentSaid("Not saved"))
    outbox.put(AgentWriting("The next"))
    await outbox.send()
    outbox.saved(RunEventId(2, 1))
    await bus.remove(RUN)

    outbox.put(AgentSaid("New"))
    await outbox.send()

    assert await published(bus) == [("2-2", "Not saved"), ("2-4", "New")]


async def test_it_does_not_say_again_what_is_there(
    bus: FlakyBus, outbox: RunOutbox, monkeypatch: pytest.MonkeyPatch
) -> None:
    """It only looks how far it got."""
    outbox.put(AgentSaid("One"))
    await outbox.send()
    sent: list[int] = []

    async def count(_: EntityId, events: Sequence[RunEvent]) -> None:
        sent.append(len(events))

    monkeypatch.setattr(bus, "publish", count)
    outbox.put(AgentSaid("Two"))
    await outbox.send()

    assert sent == [1]


async def test_it_knows_when_all_is_saved(outbox: RunOutbox) -> None:
    """What is only for those who watch does not count."""
    assert await outbox.wait_until_saved()

    outbox.put(AgentSaid("One"))
    outbox.put(AgentSaid("Two"))
    outbox.put(AgentWriting("The next"))
    outbox.saved(RunEventId(2, 1))
    assert not await outbox.wait_until_saved()

    outbox.saved(RunEventId(2, 2))
    assert await outbox.wait_until_saved()


async def test_it_gives_signs_of_life(bus: FlakyBus, outbox: RunOutbox) -> None:
    """When there is nothing else to say."""
    async with sending(outbox), asyncio.timeout(2):
        (event,) = await bus.published(RUN, None, 2)

    assert event.what == RunWorkerSign(leaving=False)


async def test_it_goes_on_once_the_bus_is_back(
    bus: FlakyBus, outbox: RunOutbox, caplog: pytest.LogCaptureFixture
) -> None:
    """Nothing is lost, and it does not give up."""
    bus.is_there = False
    with caplog.at_level(logging.WARNING):
        async with sending(outbox), asyncio.timeout(2):
            outbox.put(AgentSaid("One"))
            while "Could not say how run 1 is" not in caplog.text:
                await asyncio.sleep(0.01)
            bus.is_there = True
            await bus.published(RUN, None, 2)

    assert await published(bus) == [("2-1", "One")]
