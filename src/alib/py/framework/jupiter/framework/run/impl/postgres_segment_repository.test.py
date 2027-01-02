"""Tests for which files have what happened in runs, in Postgres."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.run import Run
from jupiter.framework.run.segment import RunSegment, RunSegmentRepository
from jupiter.framework.testing.sample_context import sample_ctx
from jupiter.framework.testing.sample_world import PostgresSampleWorld


def segment(epoch: int, first: int, last: int) -> RunSegment:
    """A file with some events of one worker."""
    return RunSegment(
        RunEventId(epoch, first), RunEventId(epoch, last), f"{epoch}-{first}.jsonl"
    )


SEGMENTS = [segment(1, 1, 3), segment(1, 5, 20), segment(2, 1, 1)]


@pytest.fixture()
async def run_ref_id(postgres_sample_world: PostgresSampleWorld) -> EntityId:
    """A run with some files, which were not added in order."""
    async with postgres_sample_world.uow() as uow:
        run = await uow.get_for(Run).create(Run.new_run(sample_ctx(), "Review", 2.0))
        for one in reversed(SEGMENTS):
            await uow.get(RunSegmentRepository).add(run.ref_id, one)
    return run.ref_id


@pytest.mark.parametrize(
    ("after", "found"),
    [
        (None, SEGMENTS),
        (RunEventId(1, 2), SEGMENTS),
        (RunEventId(1, 3), SEGMENTS[1:]),
        (RunEventId(1, 20), SEGMENTS[2:]),
        (RunEventId(2, 1), []),
    ],
)
async def test_those_with_anything_after_an_event_are_found_in_order(
    postgres_sample_world: PostgresSampleWorld,
    run_ref_id: EntityId,
    after: RunEventId | None,
    found: list[RunSegment],
) -> None:
    """Also if the event is in the middle of one."""
    async with postgres_sample_world.uow() as uow:
        assert await uow.get(RunSegmentRepository).find_after(run_ref_id, after) == (
            found
        )


async def test_the_last_event_is_that_of_the_last_worker(
    postgres_sample_world: PostgresSampleWorld, run_ref_id: EntityId
) -> None:
    """It may have said less than the one before."""
    async with postgres_sample_world.uow() as uow:
        other = await uow.get_for(Run).create(Run.new_run(sample_ctx(), "Review", 2.0))
        segments = uow.get(RunSegmentRepository)

        assert await segments.find_last(run_ref_id) == RunEventId(2, 1)
        assert await segments.find_last(other.ref_id) is None


async def test_those_of_one_run_can_be_forgotten(
    postgres_sample_world: PostgresSampleWorld, run_ref_id: EntityId
) -> None:
    """Those of the others stay."""
    async with postgres_sample_world.uow() as uow:
        other = await uow.get_for(Run).create(Run.new_run(sample_ctx(), "Review", 2.0))
        segments = uow.get(RunSegmentRepository)
        await segments.add(other.ref_id, SEGMENTS[0])

        await segments.remove_all(run_ref_id)

        assert await segments.find_after(run_ref_id, None) == []
        assert await segments.find_after(other.ref_id, None) == [SEGMENTS[0]]
