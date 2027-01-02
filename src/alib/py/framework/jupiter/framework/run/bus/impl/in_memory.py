"""A bus within one process."""

import asyncio
import time
from collections import defaultdict
from collections.abc import Callable, Sequence
from typing import Final, TypeVar

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.realm.realm import RealmCodecRegistry
from jupiter.framework.run.bus.access import RunBusAccess
from jupiter.framework.run.bus.bus import RunBus
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.input import RunInput

_FoundT = TypeVar("_FoundT")


class InMemoryRunBus(RunBus):
    """A bus within one process, for when the worker is in there too."""

    _inputs: Final[defaultdict[EntityId, list[str]]]
    _events: Final[defaultdict[EntityId, dict[RunEventId, str]]]
    # It outlives the events themselves.
    _last_event_ids: Final[dict[EntityId, RunEventId]]
    # Until when each of them does, unless they say so again.
    _followers: Final[defaultdict[EntityId, dict[tuple[EntityId, str], float]]]
    _changed: Final[asyncio.Condition]

    def __init__(self, codecs: RealmCodecRegistry) -> None:
        """Constructor."""
        super().__init__(codecs)
        self._inputs = defaultdict(list)
        self._events = defaultdict(dict)
        self._last_event_ids = {}
        self._followers = defaultdict(dict)
        self._changed = asyncio.Condition()

    async def tell_worker(self, run_ref_id: EntityId, message: RunInput) -> None:
        """Tell the worker of a run something."""
        self._inputs[run_ref_id].append(self._to_text(message))
        await self._wake_all()

    async def told_worker(
        self, run_ref_id: EntityId, after: str | None, wait_seconds: float
    ) -> list[tuple[str, RunInput]]:
        """What the worker was told after the message with an id."""
        # The id is how many there were with it.
        seen = int(after or 0)
        return [
            (str(number), self._from_text(RunInput, text))
            for number, text in await self._find(
                lambda: list(enumerate(self._inputs[run_ref_id], 1))[seen:],
                wait_seconds,
            )
        ]

    async def publish(self, run_ref_id: EntityId, events: Sequence[RunEvent]) -> None:
        """Say what happened in a run."""
        for event in events:
            last = self._last_event_ids.get(run_ref_id)
            if last is None or event.event_id > last:
                self._events[run_ref_id][event.event_id] = self._to_text(event)
                self._last_event_ids[run_ref_id] = event.event_id
        await self._wake_all()

    async def last_published(self, run_ref_id: EntityId) -> RunEventId | None:
        """The id of the last event that is there."""
        return max(self._events[run_ref_id], default=None)

    async def published(
        self, run_ref_id: EntityId, after: RunEventId | None, wait_seconds: float
    ) -> list[RunEvent]:
        """What happened in a run after an event."""
        return [
            self._from_text(RunEvent, text)
            for text in await self._find(
                lambda: [
                    text
                    for event_id, text in self._events[run_ref_id].items()
                    if after is None or event_id > after
                ],
                wait_seconds,
            )
        ]

    async def forget_published(self, run_ref_id: EntityId, through: RunEventId) -> None:
        """Throw away what happened up to an event."""
        kept = self._events[run_ref_id]
        for event_id in [event_id for event_id in kept if event_id <= through]:
            del kept[event_id]

    async def note_follower(
        self, run_ref_id: EntityId, user_ref_id: EntityId, name: str, seconds: float
    ) -> None:
        """Say that a user follows a run, for so long."""
        self._followers[run_ref_id][user_ref_id, name] = time.monotonic() + seconds

    async def forget_follower(
        self, run_ref_id: EntityId, user_ref_id: EntityId, name: str
    ) -> None:
        """Say that a user does not follow a run any more."""
        self._followers[run_ref_id].pop((user_ref_id, name), None)

    async def find_followers(self, run_ref_id: EntityId) -> set[EntityId]:
        """The users who follow a run at the moment."""
        return {
            user_ref_id
            for (user_ref_id, _), until in self._followers[run_ref_id].items()
            if until > time.monotonic()
        }

    async def let_in(self, run_ref_id: EntityId) -> RunBusAccess:
        """Let the next worker of a run in, which is in this process already."""
        return RunBusAccess(f"run-{run_ref_id}", "")

    async def keep_in(self, run_ref_id: EntityId) -> None:
        """Have a worker still be let in, which all are here."""

    async def remove(self, run_ref_id: EntityId) -> None:
        """Throw away all that was said in a run."""
        self._inputs.pop(run_ref_id, None)
        self._events.pop(run_ref_id, None)
        self._last_event_ids.pop(run_ref_id, None)

    async def _wake_all(self) -> None:
        async with self._changed:
            self._changed.notify_all()

    async def _find(
        self, look: Callable[[], list[_FoundT]], wait_seconds: float
    ) -> list[_FoundT]:
        """What there is to find, now or within a while."""
        try:
            async with asyncio.timeout(wait_seconds), self._changed:
                await self._changed.wait_for(look)
        except TimeoutError:
            pass
        return look()
