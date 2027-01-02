"""Tests for the runs in Postgres."""

import asyncio

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.run.run import Run, RunNotFoundError, RunRepository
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
