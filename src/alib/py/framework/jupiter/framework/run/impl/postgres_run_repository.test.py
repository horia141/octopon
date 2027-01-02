"""Tests for the runs in Postgres."""

import asyncio
from dataclasses import replace

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.run.run import Run, RunNotFoundError, RunRepository
from jupiter.framework.run.status import RunStatus
from jupiter.framework.testing.sample_context import sample_ctx
from jupiter.framework.testing.sample_world import PostgresSampleWorld


async def test_it_is_there_as_it_was_saved(
    postgres_sample_world: PostgresSampleWorld,
) -> None:
    """With all that it has."""
    async with postgres_sample_world.uow() as uow:
        run = await uow.get_for(Run).create(
            Run.new_run(sample_ctx(), "ReviewBookUseCase", 2.0).start_from(
                sample_ctx(), RunPayload('{"wish": "be kind"}')
            )
        )

    async with postgres_sample_world.uow() as uow:
        loaded = await uow.get(RunRepository).load_locked(run.ref_id)

    assert loaded.brief == RunPayload('{"wish": "be kind"}')
    assert (loaded.use_case, loaded.cost_limit_usd) == ("ReviewBookUseCase", 2.0)


async def test_only_one_at_a_time_changes_it(
    postgres_sample_world: PostgresSampleWorld,
) -> None:
    """So nothing that somebody says gets lost, however many say something at once."""
    async with postgres_sample_world.uow() as uow:
        run = await uow.get_for(Run).create(
            Run.new_run(sample_ctx(), "ReviewBookUseCase", 2.0)
        )

    async def tell() -> None:
        async with postgres_sample_world.uow() as uow:
            locked = await uow.get(RunRepository).load_locked(run.ref_id)
            await asyncio.sleep(0.01)
            await uow.get_for(Run).save(
                locked.take_command(sample_ctx(), RunCommandKind.SAY)
            )

    await asyncio.gather(*(tell() for _ in range(5)))

    async with postgres_sample_world.uow() as uow:
        assert (await uow.get_for(Run).load_by_id(run.ref_id)).command_count == 5


async def test_one_that_does_not_exist_is_not_found(
    postgres_sample_world: PostgresSampleWorld,
) -> None:
    """As with every entity."""
    with pytest.raises(RunNotFoundError, match="Run with id 404 does not exist"):
        async with postgres_sample_world.uow() as uow:
            await uow.get(RunRepository).load_locked(EntityId("404"))


async def test_those_with_a_worker_or_in_need_of_one_are_looked_after(
    postgres_sample_world: PostgresSampleWorld,
) -> None:
    """Those that wait the longest come first."""
    found = [
        await save_run(postgres_sample_world, status, has_worker, minutes)
        for status, has_worker, minutes in (
            (RunStatus.QUEUED, False, 1),
            (RunStatus.IDLE, True, 2),
            (RunStatus.ENDED, True, 3),
            (RunStatus.QUEUED, False, 0),
        )
    ]
    for status in (RunStatus.IDLE, RunStatus.ASKING, RunStatus.ENDED):
        await save_run(postgres_sample_world, status, has_worker=False)

    async with postgres_sample_world.uow() as uow:
        runs = await uow.get(RunRepository).find_to_look_after()

    assert [run.ref_id for run in runs] == [found[at] for at in (3, 0, 1, 2)]


async def test_those_with_something_to_do_are_counted(
    postgres_sample_world: PostgresSampleWorld,
) -> None:
    """One that waits for people costs next to nothing."""
    for status in RunStatus:
        await save_run(postgres_sample_world, status, has_worker=True)
    await save_run(postgres_sample_world, RunStatus.QUEUED, has_worker=False)

    async with postgres_sample_world.uow() as uow:
        assert await uow.get(RunRepository).count_at_work() == 2


async def save_run(
    world: PostgresSampleWorld, status: RunStatus, has_worker: bool, minutes: int = 0
) -> EntityId:
    """A run that is that far, since a while."""
    ctx = sample_ctx(Timestamp.from_components(2026, 6, 15, 9, minutes))
    async with world.uow() as uow:
        run = await uow.get_for(Run).create(
            replace(
                Run.new_run(ctx, "ReviewBookUseCase", 2.0),
                status=status,
                has_worker=has_worker,
            )
        )
    return run.ref_id
