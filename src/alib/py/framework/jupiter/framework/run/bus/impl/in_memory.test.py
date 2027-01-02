"""Tests for a bus within one process. What every bus does is tested for it too."""

import asyncio

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.bus.impl.in_memory import InMemoryRunBus
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.events_saved import RunEventsSaved
from jupiter.framework.run.message.input import RunInput
from jupiter.framework.testing.sample_run_world import run_codecs


async def test_something_for_another_run_does_not_end_the_wait() -> None:
    """Who waits is woken by it, and waits on."""
    bus = InMemoryRunBus(run_codecs())
    message = RunInput(RunEventsSaved(RunEventId(1, 1)))
    waiting = asyncio.create_task(bus.told_worker(EntityId("1"), None, 5))
    await asyncio.sleep(0.01)

    await bus.tell_worker(EntityId("2"), message)
    await asyncio.sleep(0.01)
    assert not waiting.done()

    await bus.tell_worker(EntityId("1"), message)
    assert await waiting == [("1", message)]
