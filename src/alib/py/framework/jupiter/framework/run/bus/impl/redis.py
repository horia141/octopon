"""A bus on the streams of Redis."""

import math
import secrets
import time
from collections.abc import AsyncIterator, Sequence
from contextlib import asynccontextmanager
from typing import Final, cast

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.realm.realm import RealmCodecRegistry
from jupiter.framework.run.bus.access import RunBusAccess
from jupiter.framework.run.bus.bus import RunBus, RunBusError
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.input import RunInput
from redis.asyncio import Redis
from redis.exceptions import RedisError, ResponseError

# The only field of each entry.
_FIELD: Final[bytes] = b"message"
# A worker reads what it is told at once. This is only for when nobody does.
_MOST_INPUTS: Final[int] = 1000
# The client takes Redis for gone if it says nothing for 5 seconds, also while it waits.
_LONGEST_READ_SECONDS: Final[float] = 2
# How Redis says that an id is not after the last one.
_NOT_AFTER_THE_LAST: Final[str] = "equal or smaller"

# What the client gives for an entry, which its types do not say.
_Entry = tuple[bytes, dict[bytes, bytes]]


class RedisRunBus(RunBus):
    """A bus on the streams of Redis.

    The ids of the events are those of the entries in the stream. So it is Redis that
    refuses what is there already, and what a worker says after the next one spoke.

    Each run has a user of its own in Redis, for its worker, which can reach only the two
    streams of that run.
    """

    _redis: Final[Redis]
    # What Redis knows the passwords of the workers by, as it does not save its users.
    _password_hashes: Final[dict[str, str]]

    def __init__(self, codecs: RealmCodecRegistry, redis: Redis) -> None:
        """Constructor."""
        super().__init__(codecs)
        self._redis = redis
        self._password_hashes = {}

    async def tell_worker(self, run_ref_id: EntityId, message: RunInput) -> None:
        """Tell the worker of a run something."""
        async with _reaching_redis():
            await self._redis.xadd(
                _input_key(run_ref_id),
                {_FIELD: self._to_text(message)},
                maxlen=_MOST_INPUTS,
            )

    async def told_worker(
        self, run_ref_id: EntityId, after: str | None, wait_seconds: float
    ) -> list[tuple[str, RunInput]]:
        """What the worker was told after the message with an id."""
        return [
            (entry_id, self._from_text(RunInput, text))
            for entry_id, text in await self._read(
                _input_key(run_ref_id), after, wait_seconds
            )
        ]

    async def publish(self, run_ref_id: EntityId, events: Sequence[RunEvent]) -> None:
        """Say what happened in a run."""
        async with _reaching_redis():
            async with self._redis.pipeline(transaction=False) as pipeline:
                for event in events:
                    pipeline.xadd(
                        _event_key(run_ref_id),
                        {_FIELD: self._to_text(event)},
                        id=str(event.event_id),
                    )
                replies = await pipeline.execute(raise_on_error=False)
            for reply in replies:
                if isinstance(reply, ResponseError) and _NOT_AFTER_THE_LAST in str(
                    reply
                ):
                    continue
                if isinstance(reply, Exception):
                    raise reply

    async def last_published(self, run_ref_id: EntityId) -> RunEventId | None:
        """The id of the last event that is there."""
        async with _reaching_redis():
            entries = cast(
                list[_Entry],
                await self._redis.xrevrange(_event_key(run_ref_id), count=1),
            )
        return RunEventId.parse(entries[0][0].decode()) if entries else None

    async def published(
        self, run_ref_id: EntityId, after: RunEventId | None, wait_seconds: float
    ) -> list[RunEvent]:
        """What happened in a run after an event."""
        return [
            self._from_text(RunEvent, text)
            for _, text in await self._read(
                _event_key(run_ref_id),
                None if after is None else str(after),
                wait_seconds,
            )
        ]

    async def forget_published(self, run_ref_id: EntityId, through: RunEventId) -> None:
        """Throw away what happened up to an event."""
        async with _reaching_redis():
            await self._redis.xtrim(
                _event_key(run_ref_id),
                minid=str(RunEventId(through.epoch, through.seq + 1)),
                approximate=False,
            )

    async def note_follower(
        self, run_ref_id: EntityId, user_ref_id: EntityId, name: str, seconds: float
    ) -> None:
        """Say that a user follows a run, for so long."""
        key, now = _follower_key(run_ref_id), time.time()
        async with _reaching_redis():
            async with self._redis.pipeline() as pipeline:
                pipeline.zremrangebyscore(key, "-inf", now)
                pipeline.zadd(key, {f"{user_ref_id}/{name}": now + seconds})
                # The others last no longer than that either.
                pipeline.expire(key, math.ceil(seconds))
                await pipeline.execute()

    async def forget_follower(
        self, run_ref_id: EntityId, user_ref_id: EntityId, name: str
    ) -> None:
        """Say that a user does not follow a run any more."""
        async with _reaching_redis():
            await self._redis.zrem(_follower_key(run_ref_id), f"{user_ref_id}/{name}")

    async def find_followers(self, run_ref_id: EntityId) -> set[EntityId]:
        """The users who follow a run at the moment."""
        async with _reaching_redis():
            followers = cast(
                list[bytes],
                await self._redis.zrangebyscore(
                    _follower_key(run_ref_id), time.time(), "+inf"
                ),
            )
        return {EntityId(it.decode().split("/")[0]) for it in followers}

    async def let_in(self, run_ref_id: EntityId) -> RunBusAccess:
        """Let the next worker of a run in, and the one before it out."""
        access = RunBusAccess(_user(run_ref_id), secrets.token_urlsafe(32))
        async with _reaching_redis():
            # This also ends what the one before has open, which a new password would not.
            await self._redis.acl_deluser(access.user)
            await self._let_in(run_ref_id, f">{access.password}")
        return access

    async def keep_in(self, run_ref_id: EntityId) -> None:
        """Have a worker still be let in, also if Redis was started again since."""
        user = _user(run_ref_id)
        async with _reaching_redis():
            known = await self._redis.acl_getuser(user)
            hashes = cast(list[str], known["passwords"]) if known else []
            if hashes:
                self._password_hashes[user] = hashes[0]
            elif password_hash := self._password_hashes.get(user):
                await self._let_in(run_ref_id, f"#{password_hash}")

    async def remove(self, run_ref_id: EntityId) -> None:
        """Throw away all that was said in a run."""
        self._password_hashes.pop(_user(run_ref_id), None)
        async with _reaching_redis():
            await self._redis.acl_deluser(_user(run_ref_id))
            await self._redis.delete(_input_key(run_ref_id), _event_key(run_ref_id))

    async def _let_in(self, run_ref_id: EntityId, password: str) -> None:
        """Have a user for a run, with a password in one of the ways that Redis takes it."""
        await self._redis.execute_command(  # type: ignore[no-untyped-call]
            "ACL",
            "SETUSER",
            _user(run_ref_id),
            *("reset", "on", password),
            *(f"%R~{_input_key(run_ref_id)}", f"%RW~{_event_key(run_ref_id)}"),
            *("+xread", "+xadd", "+xrevrange"),
        )

    async def _read(
        self, key: str, after: str | None, wait_seconds: float
    ) -> list[tuple[str, bytes]]:
        """The entries of a stream after one, each with its id."""
        streams: list[tuple[bytes, list[_Entry]]] = []
        # Even without any time to wait, it has a look.
        reads = max(1, math.ceil(wait_seconds / _LONGEST_READ_SECONDS))
        while not streams and reads > 0:
            reads -= 1
            async with _reaching_redis():
                streams = cast(
                    list[tuple[bytes, list[_Entry]]],
                    await self._redis.xread(
                        {key: after or "0"},
                        # To Redis, 0 is forever.
                        block=max(
                            1, round(min(wait_seconds, _LONGEST_READ_SECONDS) * 1000)
                        ),
                    ),
                )
        return [
            (entry_id.decode(), fields[_FIELD])
            for _, entries in streams
            for entry_id, fields in entries
        ]


@asynccontextmanager
async def _reaching_redis() -> AsyncIterator[None]:
    """Say of whatever goes wrong with Redis that the bus cannot be reached."""
    try:
        yield
    except RedisError as err:
        raise RunBusError("Cannot reach Redis") from err


def _user(run_ref_id: EntityId) -> str:
    return f"run-{run_ref_id}"


def _input_key(run_ref_id: EntityId) -> str:
    return f"run:{run_ref_id}:in"


def _event_key(run_ref_id: EntityId) -> str:
    return f"run:{run_ref_id}:out"


def _follower_key(run_ref_id: EntityId) -> str:
    """Nothing that its worker can reach."""
    return f"run:{run_ref_id}:followers"
