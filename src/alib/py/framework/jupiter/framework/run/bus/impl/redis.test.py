"""Tests for a bus on Redis. What every bus does is tested for it too."""

import asyncio
from unittest.mock import MagicMock

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.agent.said import AgentSaid
from jupiter.framework.run.bus.bus import RunBusError
from jupiter.framework.run.bus.impl.redis import RedisRunBus
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.events_saved import RunEventsSaved
from jupiter.framework.run.message.input import RunInput
from jupiter.framework.testing.fixed_time_provider import DEFAULT_TEST_TIME
from jupiter.framework.testing.sample_run_world import redis_client, run_codecs
from redis.asyncio import Redis

RUN = EntityId("7")
EVENT = RunEvent(RunEventId(1, 1), DEFAULT_TEST_TIME, AgentSaid("Hello"))
INPUT = RunInput(RunEventsSaved(RunEventId(1, 1)))


async def test_all_the_keys_of_a_run_start_with_it() -> None:
    """What may be reached with them can then be limited to one run."""
    async with redis_client() as redis:
        bus = RedisRunBus(run_codecs(), redis)
        await bus.publish(RUN, [EVENT])
        await bus.tell_worker(RUN, INPUT)

        assert sorted(await redis.keys()) == [b"run:7:in", b"run:7:out"]


async def test_a_long_wait_is_made_of_short_ones(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The client would give up on a long one, and say that Redis is not there."""
    monkeypatch.setattr(
        "jupiter.framework.run.bus.impl.redis._LONGEST_READ_SECONDS", 0.05
    )
    async with redis_client() as redis:
        bus = RedisRunBus(run_codecs(), redis)
        reads = MagicMock(wraps=redis.xread)
        monkeypatch.setattr(redis, "xread", reads)

        assert await bus.told_worker(RUN, None, 0.12) == []
        assert [read.kwargs["block"] for read in reads.call_args_list] == [50, 50, 50]

        waiting = asyncio.create_task(bus.told_worker(RUN, None, 5))
        await asyncio.sleep(0.12)
        await bus.tell_worker(RUN, INPUT)
        assert [message for _, message in await waiting] == [INPUT]


async def test_it_says_if_redis_is_not_there() -> None:
    """For whatever it was asked to do."""
    # Nothing listens on this port.
    redis = Redis.from_url("redis://127.0.0.1:1")
    bus = RedisRunBus(run_codecs(), redis)

    for doing in (
        bus.tell_worker(RUN, INPUT),
        bus.told_worker(RUN, None, 0.01),
        bus.publish(RUN, [EVENT]),
        bus.last_published(RUN),
        bus.published(RUN, None, 0.01),
        bus.forget_published(RUN, RunEventId(1, 1)),
        bus.remove(RUN),
    ):
        with pytest.raises(RunBusError, match="Cannot reach Redis"):
            await doing


async def test_an_event_that_is_refused_for_another_reason_is_an_error() -> None:
    """It is not taken for one that is there already."""
    async with redis_client() as redis:
        bus = RedisRunBus(run_codecs(), redis)
        await redis.set("run:7:out", "no stream")

        with pytest.raises(RunBusError):
            await bus.publish(RUN, [EVENT])
