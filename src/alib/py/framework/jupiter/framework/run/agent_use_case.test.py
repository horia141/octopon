"""Tests for a use case that an agent works for."""

from pathlib import Path
from unittest.mock import Mock

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.mutation_inovcation.invocation_record import (
    MutationInvocationResult,
)
from jupiter.framework.run.agent_use_case import AgentUseCase, find_agent_use_cases
from jupiter.framework.run.command import RunCommand
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.run import Run
from jupiter.framework.run.status import RunStatus
from jupiter.framework.storage.repository import EntityNotFoundError
from jupiter.framework.testing import sample_run_world
from jupiter.framework.testing.sample_run_world import (
    COST_LIMIT_USD,
    ReviewBookBrief,
    ReviewBookResult,
    ReviewBookUseCase,
    SampleRunWorld,
    run_bus,
    run_codecs,
)
from jupiter.framework.testing.sample_world import AnySampleWorld


async def test_executing_it_only_starts_a_run(sample_world: AnySampleWorld) -> None:
    """All that a worker needs is saved with it."""
    async with run_bus("in-memory") as bus:
        world = SampleRunWorld.on(sample_world, bus)
        run_ref_id = await world.start_review("be kind")

        async with sample_world.uow() as uow:
            run = await uow.get_for(Run).load_by_id(run_ref_id)
            commands = await uow.get_for(RunCommand).find_all(run_ref_id)

        assert (run.use_case, run.status) == ("ReviewBookUseCase", RunStatus.QUEUED)
        assert run.cost_limit_usd == COST_LIMIT_USD
        assert run.brief is not None
        assert run.brief.unpack(run_codecs(), ReviewBookBrief).wish == "be kind"
        assert [(c.number, c.kind, c.user_ref_id) for c in commands] == [
            (1, RunCommandKind.START, EntityId("7"))
        ]
        # What is done is noted down as for every use case.
        (record,) = world.invocations.records
        assert record.result == MutationInvocationResult.SUCCESS


async def test_there_is_no_run_if_it_cannot_be_prepared(
    sample_world: AnySampleWorld,
) -> None:
    """Here, as there is no such book."""
    async with run_bus("in-memory") as bus:
        world = SampleRunWorld.on(sample_world, bus)

        with pytest.raises(EntityNotFoundError):
            await world.review(EntityId("404"), "be kind")

        async with sample_world.uow() as uow:
            assert await uow.get_for(Run).find_all() == []


def test_it_knows_the_types_of_what_goes_in_and_comes_out() -> None:
    """The worker reads the one, and the server the other."""
    assert ReviewBookUseCase.brief_type() is ReviewBookBrief
    assert ReviewBookUseCase.result_type() is ReviewBookResult


def test_they_are_found_by_name() -> None:
    """That is what their runs have."""
    found = find_agent_use_cases(sample_run_world)

    assert found == {"ReviewBookUseCase": ReviewBookUseCase}


async def test_it_need_not_have_anything_for_a_worker(tmp_path: Path) -> None:
    """Then that gets the brief, and starts in an empty folder."""
    brief = ReviewBookBrief(book_ref_id=EntityId("5"), wish="be kind")

    assert await AgentUseCase.equip(Mock(), brief) is brief
    await AgentUseCase.set_up(brief, tmp_path)

    assert list(tmp_path.iterdir()) == []
