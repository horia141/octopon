"""Tests for deleting a run."""

from pathlib import Path

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.object_store.object_store import ObjectNotFoundError
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.bus.impl.in_memory import InMemoryRunBus
from jupiter.framework.run.lease import RunLeaseRepository
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.run import RunNotFoundError
from jupiter.framework.run.segment import RunSegmentRepository
from jupiter.framework.run.service.record import memory_key
from jupiter.framework.run.service.remove import RemoveRunService
from jupiter.framework.run.service.tell import TellRunService
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from jupiter.framework.testing.sample_context import sample_ctx
from jupiter.framework.testing.sample_run_world import SampleRunWorld, run_codecs
from jupiter.framework.testing.sample_world import AnySampleWorld


async def _run_with_everything(world: SampleRunWorld) -> tuple[EntityId, str]:
    """A run that has something of each kind, and the key of one of its files."""
    run_ref_id = await world.start_review()
    await TellRunService(world.ports).give_to_worker(sample_ctx(), run_ref_id, 10)
    said = RunEvent(RunEventId(1, 1), DEFAULT_TEST_TIME, AgentSaid("Hello"))
    await world.record_run().record(sample_ctx(), run_ref_id, [said])
    async with world.sample.uow() as uow:
        await uow.get(RunLeaseRepository).take(run_ref_id, "somebody", 60)
        (segment,) = await uow.get(RunSegmentRepository).find_after(run_ref_id, None)
    return run_ref_id, segment.object_key


async def test_all_of_it_is_gone(sample_world: AnySampleWorld, tmp_path: Path) -> None:
    """And nothing of the others. Deleting it again does nothing."""
    world = SampleRunWorld.on(sample_world, InMemoryRunBus(run_codecs()), tmp_path)
    run_ref_id, key = await _run_with_everything(world)
    other_ref_id, other_key = await _run_with_everything(world)

    for _ in range(2):
        await RemoveRunService(world.ports).do_it(sample_ctx(), run_ref_id)

    with pytest.raises(RunNotFoundError):
        await world.load_run(run_ref_id)
    assert await world.load_commands(run_ref_id) == []
    assert await world.load_run(other_ref_id)
    assert len(await world.load_commands(other_ref_id)) == 1
    with pytest.raises(ObjectNotFoundError):
        await world.ports.need_object_store().load(key)
    assert await world.ports.need_object_store().load(other_key)


async def test_its_agent_forgets(sample_world: AnySampleWorld, tmp_path: Path) -> None:
    """All else stays, and it does not matter if there is nothing to forget."""
    world = SampleRunWorld.on(sample_world, InMemoryRunBus(run_codecs()), tmp_path)
    run_ref_id, key = await _run_with_everything(world)
    object_store = world.ports.need_object_store()
    await object_store.save(memory_key(run_ref_id), b"All of it")

    for _ in range(2):
        await RemoveRunService(world.ports).forget(run_ref_id)

    with pytest.raises(ObjectNotFoundError):
        await object_store.load(memory_key(run_ref_id))
    assert await object_store.load(key)
