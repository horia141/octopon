"""Tests for what every bus does, each of them on all there are."""

import asyncio
from collections.abc import AsyncIterator

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.bus.bus import RunBus
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.events_saved import RunEventsSaved
from jupiter.framework.run.message.input import RunInput
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from jupiter.framework.testing.sample_run_world import BUS_KINDS, run_bus

RUN = EntityId("1")
# For something that is there, or is not going to be.
AT_ONCE = 0.01
# For something that comes while it is waited for.
A_WHILE = 5.0


@pytest.fixture(params=BUS_KINDS)
async def bus(request: pytest.FixtureRequest) -> AsyncIterator[RunBus]:
    """One of each kind."""
    async with run_bus(request.param) as the_bus:
        yield the_bus


def event(epoch: int, seq: int, text: str = "Hello") -> RunEvent:
    """Something that a worker said."""
    return RunEvent(RunEventId(epoch, seq), DEFAULT_TEST_TIME, AgentSaid(text))


def saved(seq: int) -> RunInput:
    """Something that a worker is told."""
    return RunInput(RunEventsSaved(RunEventId(1, seq)))


async def published(bus: RunBus, after: RunEventId | None = None) -> list[str]:
    """The ids of the events that are there."""
    return [str(e.event_id) for e in await bus.published(RUN, after, AT_ONCE)]


async def test_a_worker_is_told_all_in_order(bus: RunBus) -> None:
    """From the start, or after what it heard already."""
    for seq in (1, 2, 3):
        await bus.tell_worker(RUN, saved(seq))

    told = await bus.told_worker(RUN, None, AT_ONCE)
    assert [message for _, message in told] == [saved(1), saved(2), saved(3)]

    rest = await bus.told_worker(RUN, told[1][0], AT_ONCE)
    assert [message for _, message in rest] == [saved(3)]


async def test_a_worker_waits_for_what_it_is_told(bus: RunBus) -> None:
    """It gets it as soon as it comes."""
    waiting = asyncio.create_task(bus.told_worker(RUN, None, A_WHILE))
    await asyncio.sleep(0.05)
    await bus.tell_worker(RUN, saved(1))

    async with asyncio.timeout(2):
        assert [message for _, message in await waiting] == [saved(1)]


async def test_waiting_ends_without_anything(bus: RunBus) -> None:
    """Neither side waits forever."""
    assert await bus.told_worker(RUN, None, AT_ONCE) == []
    assert await bus.published(RUN, None, AT_ONCE) == []
    assert await bus.last_published(RUN) is None


async def test_any_number_can_follow_from_anywhere(bus: RunBus) -> None:
    """Reading something does not take it away from others."""
    await bus.publish(RUN, [event(1, seq, f"Number {seq}") for seq in range(1, 4)])

    assert await published(bus) == ["1-1", "1-2", "1-3"]
    assert await published(bus, RunEventId(1, 2)) == ["1-3"]
    assert await published(bus) == ["1-1", "1-2", "1-3"]
    assert await bus.published(RUN, RunEventId(1, 2), AT_ONCE) == [
        event(1, 3, "Number 3")
    ]


async def test_those_who_follow_wait_for_what_comes(bus: RunBus) -> None:
    """All of them get it."""
    await bus.publish(RUN, [event(1, 1)])
    waiting = [
        asyncio.create_task(bus.published(RUN, RunEventId(1, 1), A_WHILE))
        for _ in range(3)
    ]
    await asyncio.sleep(0.05)
    await bus.publish(RUN, [event(1, 2)])

    async with asyncio.timeout(2):
        assert await asyncio.gather(*waiting) == [[event(1, 2)]] * 3


async def test_saying_something_twice_changes_nothing(bus: RunBus) -> None:
    """A worker that does not know whether it was heard says it again."""
    await bus.publish(RUN, [event(1, 1), event(1, 2)])
    await bus.publish(RUN, [event(1, 1), event(1, 2), event(1, 3)])

    assert await published(bus) == ["1-1", "1-2", "1-3"]


async def test_an_earlier_worker_is_not_heard_any_more(bus: RunBus) -> None:
    """Once the one that took over spoke."""
    await bus.publish(RUN, [event(1, 1), event(2, 1)])
    await bus.publish(RUN, [event(1, 2)])

    assert await published(bus) == ["1-1", "2-1"]
    assert await bus.last_published(RUN) == RunEventId(2, 1)


async def test_what_is_saved_can_go(bus: RunBus) -> None:
    """It does not come back either, also if nothing is left."""
    await bus.publish(RUN, [event(1, 1), event(1, 2), event(1, 3)])

    await bus.forget_published(RUN, RunEventId(1, 2))
    assert await published(bus) == ["1-3"]

    await bus.forget_published(RUN, RunEventId(1, 3))
    await bus.publish(RUN, [event(1, 3), event(1, 4)])
    assert await published(bus) == ["1-4"]


async def test_looking_does_not_take_waiting(bus: RunBus) -> None:
    """What is there already comes at once."""
    await bus.publish(RUN, [event(1, 1)])
    await bus.tell_worker(RUN, saved(1))

    assert await bus.published(RUN, None, 0) == [event(1, 1)]
    assert [message for _, message in await bus.told_worker(RUN, None, 0)] == [saved(1)]


async def test_runs_do_not_hear_each_other(bus: RunBus) -> None:
    """Each has streams of its own."""
    other = EntityId("11")
    await bus.publish(RUN, [event(1, 1)])
    await bus.tell_worker(RUN, saved(1))

    assert await bus.published(other, None, AT_ONCE) == []
    assert await bus.told_worker(other, None, AT_ONCE) == []


async def test_each_run_lets_in_somebody_else(bus: RunBus) -> None:
    """So a worker is never taken for that of another run."""
    assert (await bus.let_in(RUN)).user != (await bus.let_in(EntityId("11"))).user


async def test_a_worker_can_be_kept_in(bus: RunBus) -> None:
    """Also one that nobody let in, which changes nothing."""
    await bus.keep_in(RUN)
    await bus.let_in(RUN)
    await bus.keep_in(RUN)


async def test_nothing_is_left_of_one_that_is_removed(bus: RunBus) -> None:
    """Removing it again is fine."""
    await bus.publish(RUN, [event(1, 1)])
    await bus.tell_worker(RUN, saved(1))

    await bus.remove(RUN)
    await bus.remove(RUN)

    assert await bus.told_worker(RUN, None, AT_ONCE) == []
    assert await published(bus) == []


async def test_it_knows_who_follows_a_run(bus: RunBus) -> None:
    """Each user once, for as long as they do so somewhere."""
    ada, grace = EntityId("7"), EntityId("8")
    assert await bus.find_followers(RUN) == set()

    await bus.note_follower(RUN, ada, "a", A_WHILE)
    await bus.note_follower(RUN, ada, "b", A_WHILE)
    await bus.note_follower(RUN, grace, "c", A_WHILE)
    await bus.note_follower(EntityId("2"), EntityId("9"), "d", A_WHILE)
    assert await bus.find_followers(RUN) == {ada, grace}

    await bus.forget_follower(RUN, ada, "a")
    await bus.forget_follower(RUN, grace, "c")
    await bus.forget_follower(RUN, grace, "c")
    assert await bus.find_followers(RUN) == {ada}

    # They still do once the worker is gone.
    await bus.remove(RUN)
    assert await bus.find_followers(RUN) == {ada}


async def test_who_does_not_say_so_again_does_not_follow_any_more(bus: RunBus) -> None:
    """As when the server that they followed it from is gone."""
    ada, grace = EntityId("7"), EntityId("8")
    await bus.note_follower(RUN, ada, "a", AT_ONCE)
    await bus.note_follower(RUN, grace, "b", AT_ONCE)
    await bus.note_follower(RUN, grace, "b", A_WHILE)
    await asyncio.sleep(AT_ONCE * 2)

    assert await bus.find_followers(RUN) == {grace}
