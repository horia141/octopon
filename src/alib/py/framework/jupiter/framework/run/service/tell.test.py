"""Tests for telling a run something."""

import asyncio
import logging

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.run.bus.bus import RunBusError
from jupiter.framework.run.command import RunCommand
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.run.message.command_given import RunCommandGiven
from jupiter.framework.run.message.worker_start import RunWorkerStart
from jupiter.framework.run.run import Run
from jupiter.framework.run.service.tell import TellRunService
from jupiter.framework.run.status import RunStatus
from jupiter.framework.testing.sample_context import sample_ctx
from jupiter.framework.testing.sample_run_world import SampleRunWorld, run_bus
from jupiter.framework.testing.sample_world import AnySampleWorld


@pytest.fixture()
async def world(sample_world: AnySampleWorld) -> SampleRunWorld:
    """The sample domain, with runs."""
    async with run_bus("in-memory") as bus:
        return SampleRunWorld.on(sample_world, bus)


async def say(world: SampleRunWorld, run_ref_id: EntityId, text: str) -> RunCommand:
    """Save something that somebody says."""
    async with world.sample.uow() as uow:
        return await TellRunService(world.ports).save(
            uow,
            sample_ctx(),
            run_ref_id=run_ref_id,
            user_ref_id=EntityId("8"),
            kind=RunCommandKind.SAY,
            text=text,
        )


async def told(
    world: SampleRunWorld, run_ref_id: EntityId
) -> list[RunWorkerStart | RunCommandGiven]:
    """What the workers were told so far."""
    found = await world.bus.told_worker(run_ref_id, None, 0.01)
    messages = [message.what for _, message in found]
    return [m for m in messages if isinstance(m, RunWorkerStart | RunCommandGiven)]


async def test_what_is_said_gets_the_next_number(world: SampleRunWorld) -> None:
    """The first one is of the start."""
    run_ref_id = await world.start_review()

    first = await say(world, run_ref_id, "Be brief")
    second = await say(world, run_ref_id, "Be kind")

    assert (first.number, second.number) == (2, 3)
    assert (second.text, second.user_ref_id) == ("Be kind", EntityId("8"))


async def test_nothing_is_saved_if_this_is_not_the_time_for_it(
    world: SampleRunWorld,
) -> None:
    """Here, as it is over."""
    run_ref_id = await world.start_review()
    async with world.sample.uow() as uow:
        run = await uow.get_for(Run).load_by_id(run_ref_id)
        await uow.get_for(Run).save(run.end(sample_ctx()))

    with pytest.raises(InputValidationError, match="This is over"):
        await say(world, run_ref_id, "Be brief")

    async with world.sample.uow() as uow:
        assert len(await uow.get_for(RunCommand).find_all(run_ref_id)) == 1


async def test_nobody_is_told_before_there_is_a_worker(world: SampleRunWorld) -> None:
    """It gets all of it when it starts."""
    run_ref_id = await world.start_review()
    await say(world, run_ref_id, "Be brief")
    tell_run = TellRunService(world.ports)

    await tell_run.send(run_ref_id)
    assert await told(world, run_ref_id) == []

    start = await tell_run.give_to_worker(sample_ctx(), run_ref_id, at_most=1)
    assert start is not None
    assert (start.epoch, start.use_case) == (1, "ReviewBookUseCase")
    assert (start.session_id, start.cost_left_usd) == (None, 2.0)
    assert [(c.number, c.what, c.text) for c in start.commands] == [
        (1, RunCommandKind.START, ""),
        (2, RunCommandKind.SAY, "Be brief"),
    ]


async def test_a_run_gets_one_worker_at_a_time(world: SampleRunWorld) -> None:
    """Whoever wants to start another one is told that there is no need."""
    run_ref_id = await world.start_review()
    tell_run = TellRunService(world.ports)

    starts = await asyncio.gather(
        *(tell_run.give_to_worker(sample_ctx(), run_ref_id, 10) for _ in range(3))
    )

    assert sum(start is not None for start in starts) == 1
    assert (await world.load_run(run_ref_id)).epoch == 1


async def test_only_so_many_are_at_work_at_once(world: SampleRunWorld) -> None:
    """Also if all of them are started at the same moment."""
    run_ref_ids = [await world.start_review(f"Number {at}") for at in range(3)]
    tell_run = TellRunService(world.ports)

    starts = await asyncio.gather(
        *(tell_run.give_to_worker(sample_ctx(), it, at_most=2) for it in run_ref_ids)
    )

    assert sum(start is not None for start in starts) == 2


async def test_the_worker_is_told_all_that_it_did_not_take(
    world: SampleRunWorld,
) -> None:
    """That is also what somebody else could not send."""
    run_ref_id = await world.start_review()
    tell_run = TellRunService(world.ports)
    await tell_run.give_to_worker(sample_ctx(), run_ref_id, at_most=1)
    async with world.sample.uow() as uow:
        (start,) = await uow.get_for(RunCommand).find_all(run_ref_id)
        await uow.get_for(RunCommand).save(
            start.became(sample_ctx(), RunCommandStatus.TAKEN)
        )
    await say(world, run_ref_id, "Be brief")
    await say(world, run_ref_id, "Be kind")

    await tell_run.send(run_ref_id)

    given = await told(world, run_ref_id)
    assert [(g.epoch, g.text) for g in given if isinstance(g, RunCommandGiven)] == [
        (1, "Be brief"),
        (1, "Be kind"),
    ]


async def test_the_next_worker_is_told_what_the_one_before_did_not_get_done(
    world: SampleRunWorld,
) -> None:
    """It may have taken it, and is not there any more."""
    run_ref_id = await world.start_review()
    tell_run = TellRunService(world.ports)
    await tell_run.give_to_worker(sample_ctx(), run_ref_id, at_most=1)
    for text, status in (
        ("Taken", RunCommandStatus.TAKEN),
        ("Dropped", RunCommandStatus.DROPPED),
        ("Done", RunCommandStatus.DONE),
    ):
        command = await say(world, run_ref_id, text)
        async with world.sample.uow() as uow:
            await uow.get_for(RunCommand).save(command.became(sample_ctx(), status))
    await world.record_run().lose_worker(sample_ctx(), run_ref_id)

    start = await tell_run.give_to_worker(sample_ctx(), run_ref_id, at_most=1)

    assert start is not None
    assert start.epoch == 2
    assert [(c.epoch, c.number) for c in start.commands] == [(2, 1), (2, 2)]


async def test_a_run_without_a_worker_stops_at_once(world: SampleRunWorld) -> None:
    """There is nobody who would say that it did."""
    run_ref_id = await world.start_review()
    await say(world, run_ref_id, "Be brief")

    stop = await world.tell(run_ref_id, RunCommandKind.STOP)

    assert stop.status == RunCommandStatus.DONE
    assert (await world.load_run(run_ref_id)).status == RunStatus.STOPPED
    assert [command.status for command in await world.load_commands(run_ref_id)] == [
        RunCommandStatus.DROPPED,
        RunCommandStatus.DROPPED,
        RunCommandStatus.DONE,
    ]


async def test_what_is_saved_stays_so_if_it_cannot_be_sent(
    world: SampleRunWorld,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """It can be sent later, so who said it need not know."""
    run_ref_id = await world.start_review()
    tell_run = TellRunService(world.ports)
    await tell_run.give_to_worker(sample_ctx(), run_ref_id, at_most=1)
    await say(world, run_ref_id, "Be brief")

    async def not_there(*_: object) -> None:
        raise RunBusError("Cannot reach it")

    monkeypatch.setattr(world.bus, "tell_worker", not_there)
    with caplog.at_level(logging.WARNING):
        await tell_run.send(run_ref_id)

    assert f"Could not tell run {run_ref_id} something" in caplog.text


async def test_a_run_has_to_have_something_for_an_agent(world: SampleRunWorld) -> None:
    """It gets that in the same transaction that makes it."""
    async with world.sample.uow() as uow:
        run = await uow.get_for(Run).create(Run.new_run(sample_ctx(), "Nothing", 1.0))

    with pytest.raises(Exception, match="has nothing for an agent"):
        await TellRunService(world.ports).give_to_worker(sample_ctx(), run.ref_id, 1)
