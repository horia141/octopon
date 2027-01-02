"""Tests for who looks after which run, in Postgres."""

import asyncio

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.lease import RunLeaseRepository
from jupiter.framework.run.run import Run
from jupiter.framework.testing.sample_context import sample_ctx
from jupiter.framework.testing.sample_world import PostgresSampleWorld


async def new_run(world: PostgresSampleWorld) -> EntityId:
    """A run that nobody looks after yet."""
    async with world.uow() as uow:
        run = await uow.get_for(Run).create(Run.new_run(sample_ctx(), "Review", 2.0))
    return run.ref_id


async def take(
    world: PostgresSampleWorld, run_ref_id: EntityId, keeper: str, seconds: float = 60
) -> bool:
    """Try to look after a run."""
    async with world.uow() as uow:
        return await uow.get(RunLeaseRepository).take(run_ref_id, keeper, seconds)


async def test_only_one_looks_after_a_run(
    postgres_sample_world: PostgresSampleWorld,
) -> None:
    """Also if all ask at the same moment. That one can have it for longer."""
    run_ref_id = await new_run(postgres_sample_world)

    taken = await asyncio.gather(
        *(take(postgres_sample_world, run_ref_id, name) for name in "abcde")
    )

    assert sorted(taken) == [False, False, False, False, True]
    assert await take(postgres_sample_world, run_ref_id, "abcde"[taken.index(True)])


async def test_who_does_not_say_that_it_is_still_there_loses_it(
    postgres_sample_world: PostgresSampleWorld,
) -> None:
    """It may have stopped."""
    run_ref_id = await new_run(postgres_sample_world)
    assert await take(postgres_sample_world, run_ref_id, "a", seconds=-1)

    assert await take(postgres_sample_world, run_ref_id, "b")
    assert not await take(postgres_sample_world, run_ref_id, "a")


async def test_it_can_be_given_back_by_who_has_it(
    postgres_sample_world: PostgresSampleWorld,
) -> None:
    """And not by somebody else."""
    run_ref_id = await new_run(postgres_sample_world)
    await take(postgres_sample_world, run_ref_id, "a")

    async with postgres_sample_world.uow() as uow:
        await uow.get(RunLeaseRepository).give_back(run_ref_id, "b")
    assert not await take(postgres_sample_world, run_ref_id, "b")

    async with postgres_sample_world.uow() as uow:
        await uow.get(RunLeaseRepository).give_back(run_ref_id, "a")
    assert await take(postgres_sample_world, run_ref_id, "b")


async def test_it_can_be_forgotten_whoever_has_it(
    postgres_sample_world: PostgresSampleWorld,
) -> None:
    """As when the run is deleted."""
    run_ref_id = await new_run(postgres_sample_world)
    await take(postgres_sample_world, run_ref_id, "a")

    async with postgres_sample_world.uow() as uow:
        await uow.get(RunLeaseRepository).remove(run_ref_id)

    assert await take(postgres_sample_world, run_ref_id, "b")
