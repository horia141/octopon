"""Tests for following what happens in a run."""

import asyncio
from collections.abc import AsyncIterator, Sequence
from contextlib import asynccontextmanager
from pathlib import Path

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.run.agent.agent import AgentActivity
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.agent.tool_use import AgentToolUse
from jupiter.framework.run.agent.writing import AgentWriting
from jupiter.framework.run.bus.bus import RunBusError
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.message.event import RunEvent, RunHappening
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.worker_sign import RunWorkerSign
from jupiter.framework.run.news import RunNews
from jupiter.framework.run.run import Run
from jupiter.framework.run.service.follow import FollowRunService
from jupiter.framework.run.service.tell import TellRunService
from jupiter.framework.run.status import RunStatus
from jupiter.framework.storage.repository import EntityNotFoundError
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from jupiter.framework.testing.sample_context import sample_ctx
from jupiter.framework.testing.sample_run_world import (
    BUS_KINDS,
    BusKind,
    SampleRunWorld,
    run_bus,
    run_codecs,
)
from jupiter.framework.testing.sample_world import AnySampleWorld

ADA = EntityId("7")


@pytest.fixture(params=BUS_KINDS)
async def world(
    sample_world: AnySampleWorld, tmp_path: Path, request: pytest.FixtureRequest
) -> AsyncIterator[SampleRunWorld]:
    """The sample domain, with runs."""
    kind: BusKind = request.param
    async with run_bus(kind) as bus:
        yield SampleRunWorld.on(sample_world, bus, tmp_path)


@pytest.fixture()
async def run_ref_id(world: SampleRunWorld) -> EntityId:
    """A run with its first worker."""
    run_ref_id = await world.start_review()
    await TellRunService(world.ports).give_to_worker(sample_ctx(), run_ref_id, 10)
    return run_ref_id


def events(*whats: RunHappening, first: int = 1, epoch: int = 1) -> list[RunEvent]:
    """What a worker said, one after the other."""
    return [
        RunEvent(RunEventId(epoch, seq), DEFAULT_TEST_TIME, what)
        for seq, what in enumerate(whats, first)
    ]


def said(first: int, last: int) -> list[RunEvent]:
    """An agent that only counts."""
    numbers = range(first, last + 1)
    return events(*(AgentSaid(str(number)) for number in numbers), first=first)


async def publish(
    world: SampleRunWorld, run_ref_id: EntityId, what: Sequence[RunEvent]
) -> None:
    """Say something, as its worker."""
    await world.bus.publish(run_ref_id, what)


async def save(
    world: SampleRunWorld, run_ref_id: EntityId, what: Sequence[RunEvent]
) -> None:
    """Save what was said, as what looks after the run, and forget it."""
    await world.record_run().record(sample_ctx(), run_ref_id, what)
    await world.bus.forget_published(run_ref_id, what[-1].event_id)


def follower(world: SampleRunWorld, lasts_seconds: float = 0) -> FollowRunService:
    """What follows runs, for that long. Without that, it gives only what there is."""
    return FollowRunService(
        world.ports, run_codecs(), lasts_seconds, between_looks_seconds=0.02
    )


async def news_of(
    world: SampleRunWorld,
    run_ref_id: EntityId,
    after: RunEventId | None = None,
    lasts_seconds: float = 0,
) -> list[RunNews]:
    """All that there is to say of a run for a while."""
    service = follower(world, lasts_seconds)
    return [news async for news in service.follow(run_ref_id, after, ADA)]


@asynccontextmanager
async def following(
    world: SampleRunWorld, run_ref_id: EntityId
) -> AsyncIterator[list[RunNews]]:
    """Follow a run during the block. What comes is added to the list."""
    heard: list[RunNews] = []

    async def follow() -> None:
        async for news in follower(world, 60).follow(run_ref_id, None, ADA):
            heard.append(news)

    task = asyncio.create_task(follow())
    async with asyncio.timeout(10):
        while not heard:
            await asyncio.sleep(0.001)
        try:
            yield heard
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)


async def until_heard(heard: list[RunNews], what: AgentActivity) -> None:
    """Wait for something that the agent said or did."""
    while not any(event.what == what for news in heard for event in news.events):
        await asyncio.sleep(0.001)


def seqs(heard: Sequence[RunNews]) -> list[int]:
    """The numbers of all events that came, in the order that they did."""
    return [event.event_id.seq for news in heard for event in news.events]


async def test_the_first_news_has_how_far_the_run_is(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """It comes at once, also if nothing happened."""
    (news,) = await news_of(world, run_ref_id)

    assert news.run is not None
    assert (news.run.status, news.run.cost_limit_usd) == (RunStatus.QUEUED, 2.0)
    assert news.commands is not None
    assert [command.kind for command in news.commands] == [RunCommandKind.START]
    assert (news.events, news.through) == ([], None)


async def test_what_was_saved_comes_before_what_is_only_said(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """Some of it can be in both."""
    await publish(world, run_ref_id, said(1, 6))
    await save(world, run_ref_id, said(1, 2))
    await world.record_run().record(sample_ctx(), run_ref_id, said(3, 4))

    heard = await news_of(world, run_ref_id, lasts_seconds=0.1)

    assert seqs(heard) == [1, 2, 3, 4, 5, 6]
    assert heard[-1].through == RunEventId(1, 6)


@pytest.mark.parametrize("after", [1, 2, 3, 5, 6])
async def test_who_comes_back_gets_only_what_they_missed(
    world: SampleRunWorld, run_ref_id: EntityId, after: int
) -> None:
    """Wherever in all of it they were."""
    await publish(world, run_ref_id, said(1, 6))
    await save(world, run_ref_id, said(1, 3))

    heard = await news_of(world, run_ref_id, RunEventId(1, after), lasts_seconds=0.1)

    assert seqs(heard) == list(range(after + 1, 7))


async def test_what_happens_comes_while_it_does(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """Also what the agent is only writing yet."""
    async with following(world, run_ref_id) as heard:
        await publish(world, run_ref_id, events(AgentWriting("Hel")))
        await until_heard(heard, AgentWriting("Hel"))
        await publish(world, run_ref_id, events(AgentSaid("Hello"), first=2))
        await until_heard(heard, AgentSaid("Hello"))

    assert seqs(heard) == [1, 2]
    # Nothing else changed meanwhile.
    assert [news.run is not None for news in heard] == [True, False, False]


async def test_what_was_saved_and_forgotten_meanwhile_is_not_missed(
    world: SampleRunWorld, run_ref_id: EntityId, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Here whoever follows is slow."""
    published = world.bus.published
    go_on = asyncio.Event()

    async def slowly(*args: object) -> list[RunEvent]:
        await go_on.wait()
        return await published(*args)  # type: ignore[arg-type]

    monkeypatch.setattr(world.bus, "published", slowly)
    async with following(world, run_ref_id) as heard:
        await publish(world, run_ref_id, said(1, 3))
        await save(world, run_ref_id, said(1, 2))
        go_on.set()
        await until_heard(heard, AgentSaid("3"))

    assert seqs(heard) == [1, 2, 3]


async def test_how_far_it_is_comes_when_it_changes(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """With what somebody else told it."""
    async with following(world, run_ref_id) as heard:
        await world.tell(run_ref_id, RunCommandKind.SAY, "Be brief")
        while len(heard) < 2:
            await asyncio.sleep(0.001)

    assert heard[1].commands is not None
    assert [command.text for command in heard[1].commands] == ["", "Be brief"]
    assert heard[1].events == []


async def test_a_sign_of_the_worker_is_no_news(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """But what comes after it is."""
    sign = RunWorkerSign(leaving=False)
    async with following(world, run_ref_id) as heard:
        await publish(world, run_ref_id, events(sign))
        await publish(world, run_ref_id, events(AgentSaid("Hello"), first=2))
        await until_heard(heard, AgentSaid("Hello"))

    assert seqs(heard) == [2]


async def test_it_ends_with_the_run(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """There is nothing to wait for any more."""
    await world.record_run().record(sample_ctx(), run_ref_id, said(1, 2))
    async with world.sample.uow() as uow:
        run = await uow.get_for(Run).load_by_id(run_ref_id)
        await uow.get_for(Run).save(run.end(sample_ctx()))

    async with asyncio.timeout(5):
        (news,) = await news_of(world, run_ref_id, lasts_seconds=60)

    assert news.run is not None
    assert news.run.status == RunStatus.ENDED
    assert seqs([news]) == [1, 2]


async def test_what_is_saved_comes_also_without_a_bus(
    world: SampleRunWorld, run_ref_id: EntityId, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Only later."""

    async def gone(*_: object) -> None:
        raise RunBusError("Cannot reach it")

    monkeypatch.setattr(world.bus, "published", gone)
    async with following(world, run_ref_id) as heard:
        await world.record_run().record(sample_ctx(), run_ref_id, said(1, 2))
        await until_heard(heard, AgentSaid("2"))

    assert seqs(heard) == [1, 2]


async def test_a_run_that_does_not_exist_is_not_found(world: SampleRunWorld) -> None:
    """As with anything else."""
    with pytest.raises(EntityNotFoundError):
        await news_of(world, EntityId("404"))


async def test_all_of_a_long_output_is_there_to_look_at(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """Who follows gets only the start of it, before it is saved too."""
    output = "a" * 20_000
    what = events(AgentToolUse("1", "Bash", "ls", output))
    await publish(world, run_ref_id, what)
    service = follower(world)
    with pytest.raises(InputValidationError, match="no more of this, or not yet"):
        await service.load_output(run_ref_id, what[0].event_id)

    heard = await news_of(world, run_ref_id, lasts_seconds=0.1)
    await save(world, run_ref_id, what)
    later = await news_of(world, run_ref_id)

    for news in (heard, later):
        (event,) = [event for one in news for event in one.events]
        assert isinstance(event.what, AgentToolUse)
        assert (len(event.what.output or ""), event.what.cut_off) == (10_000, True)
    assert await service.load_output(run_ref_id, what[0].event_id) == output


async def test_others_can_tell_who_follows(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """Until they leave, and not if they only had a look."""
    await news_of(world, run_ref_id)
    assert await world.bus.find_followers(run_ref_id) == set()

    async with following(world, run_ref_id):
        async with asyncio.timeout(10):
            while await world.bus.find_followers(run_ref_id) != {ADA}:
                await asyncio.sleep(0.001)
        async with following(world, run_ref_id):
            pass
        # They still do in the other place.
        assert await world.bus.find_followers(run_ref_id) == {ADA}

    assert await world.bus.find_followers(run_ref_id) == set()


async def test_who_is_out_of_time_still_counts_as_following(
    world: SampleRunWorld, run_ref_id: EntityId
) -> None:
    """They are about to ask again."""
    await news_of(world, run_ref_id, lasts_seconds=0.05)

    assert await world.bus.find_followers(run_ref_id) == {ADA}


async def test_following_goes_on_if_nobody_can_be_told_of_it(
    world: SampleRunWorld, run_ref_id: EntityId, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Somebody may be sent a notification of what they see."""

    async def fail(*_: object) -> None:
        raise RunBusError("It is not there")

    monkeypatch.setattr(world.bus, "note_follower", fail)
    monkeypatch.setattr(world.bus, "forget_follower", fail)
    async with following(world, run_ref_id) as heard:
        await publish(world, run_ref_id, said(1, 1))
        await until_heard(heard, AgentSaid("1"))
