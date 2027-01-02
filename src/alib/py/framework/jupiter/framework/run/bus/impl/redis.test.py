"""Tests for a bus on Redis. What every bus does is tested for it too."""

import asyncio
import os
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
from jupiter.framework.testing.sample_run_world import (
    REDIS_URL_ENV,
    redis_client,
    run_codecs,
)
from redis.asyncio import Redis
from redis.exceptions import NoPermissionError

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


async def test_a_worker_is_let_in_to_its_own_run(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Each gets another password, and there is no user for it once the run is gone."""
    async with redis_client() as redis:
        bus = RedisRunBus(run_codecs(), redis)
        asked = MagicMock(wraps=redis.execute_command)
        monkeypatch.setattr(redis, "execute_command", asked)
        first = await bus.let_in(RUN)
        second = await bus.let_in(RUN)

        assert first.user == second.user == "run-7"
        assert first.password != second.password
        assert asked.call_args.args == (
            *("ACL", "SETUSER", "run-7", "reset", "on", f">{second.password}"),
            *("%R~run:7:in", "%RW~run:7:out", "+xread", "+xadd", "+xrevrange"),
        )

        await bus.remove(RUN)
        # There was none left to delete.
        assert await redis.acl_deluser("run-7") == 0


async def test_a_worker_stays_let_in_if_redis_starts_again() -> None:
    """With the same password, as it does not know of that. Redis does not save its users."""
    async with redis_client() as redis:

        async def passwords() -> object:
            known = await redis.acl_getuser("run-7")
            return known and known["passwords"]

        bus = RedisRunBus(run_codecs(), redis)
        # Nobody was let in, so nobody is now.
        await bus.keep_in(RUN)
        assert not await passwords()

        await bus.let_in(RUN)
        before = await passwords()
        # Another one than let it in can do this too.
        other = RedisRunBus(run_codecs(), redis)
        await other.keep_in(RUN)
        await redis.acl_deluser("run-7")
        await other.keep_in(RUN)
        assert before
        assert await passwords() == before

        # Once the run is gone, so is that.
        await other.remove(RUN)
        await other.keep_in(RUN)
        assert not await passwords()


@pytest.mark.skipif(
    REDIS_URL_ENV not in os.environ, reason="The stand-in lets everybody do everything"
)
async def test_a_worker_gets_at_nothing_else() -> None:
    """Not at other runs, and not at what it is not for. The next one takes its place."""
    other = EntityId("8")
    async with redis_client() as redis:
        bus = RedisRunBus(run_codecs(), redis)
        await bus.tell_worker(RUN, INPUT)
        await bus.tell_worker(other, INPUT)
        access = await bus.let_in(RUN)
        async with Redis.from_url(
            os.environ[REDIS_URL_ENV],
            username=access.user,
            password=access.password,
        ) as worker_redis:
            worker = RedisRunBus(run_codecs(), worker_redis)
            assert len(await worker.told_worker(RUN, None, 0.01)) == 1
            await worker.publish(RUN, [EVENT])
            assert await worker.last_published(RUN) == EVENT.event_id

            for doing in (
                worker.tell_worker(RUN, INPUT),
                worker.told_worker(other, None, 0.01),
                worker.published(other, None, 0.01),
                worker.last_published(other),
                worker.publish(other, [EVENT]),
                worker.find_followers(RUN),
                worker.note_follower(RUN, EntityId("7"), "a", 1),
                worker.forget_follower(RUN, EntityId("7"), "a"),
                worker.let_in(RUN),
                worker.remove(RUN),
            ):
                with pytest.raises(RunBusError) as caught:
                    await doing
                assert isinstance(caught.value.__cause__, NoPermissionError)

            # It can go on after Redis lost its users.
            await bus.keep_in(RUN)
            await redis.acl_deluser(access.user)
            with pytest.raises(RunBusError):
                await worker.told_worker(RUN, None, 0.01)
            await bus.keep_in(RUN)
            assert len(await worker.told_worker(RUN, None, 0.01)) == 1

            await bus.let_in(RUN)
            with pytest.raises(RunBusError):
                await worker.told_worker(RUN, None, 0.01)
        await bus.remove(RUN)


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
        bus.let_in(RUN),
        bus.keep_in(RUN),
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
