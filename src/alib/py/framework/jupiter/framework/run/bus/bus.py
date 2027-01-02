"""What carries the messages of runs."""

import abc
import json
from collections.abc import Sequence
from typing import TypeVar

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.realm.realm import RealmCodecRegistry
from jupiter.framework.run.bus.access import RunBusAccess
from jupiter.framework.run.message.event import RunEvent
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.message.input import RunInput
from jupiter.framework.value import CompositeValue

_MessageT = TypeVar("_MessageT", bound=CompositeValue)


class RunBusError(Exception):
    """Error raised when the bus cannot be reached. Trying again later may work."""


class RunBus(abc.ABC):
    """What carries the messages between the server and the workers of runs.

    Each run has two streams: of what its worker is told, and of what that says. Any number
    of others can read either of them, each from where they want to. It only carries them.
    What has to last is saved by others.
    """

    _codecs: RealmCodecRegistry

    def __init__(self, codecs: RealmCodecRegistry) -> None:
        """Constructor."""
        self._codecs = codecs

    @abc.abstractmethod
    async def tell_worker(self, run_ref_id: EntityId, message: RunInput) -> None:
        """Tell the worker of a run something."""

    @abc.abstractmethod
    async def told_worker(
        self, run_ref_id: EntityId, after: str | None, wait_seconds: float
    ) -> list[tuple[str, RunInput]]:
        """What the worker was told after the message with an id, each with its own id.

        If there is nothing, it waits for a while for something to come.
        """

    @abc.abstractmethod
    async def publish(self, run_ref_id: EntityId, events: Sequence[RunEvent]) -> None:
        """Say what happened in a run, in order.

        What is not after all that is there already is left out. So saying something twice
        changes nothing, and a worker is not heard any more once the next one spoke.
        """

    @abc.abstractmethod
    async def last_published(self, run_ref_id: EntityId) -> RunEventId | None:
        """The id of the last event that is there, which can be none.

        A worker that said more than that knows from it that something was lost.
        """

    @abc.abstractmethod
    async def published(
        self, run_ref_id: EntityId, after: RunEventId | None, wait_seconds: float
    ) -> list[RunEvent]:
        """What happened in a run after an event, of what is still there.

        If there is nothing, it waits for a while for something to come.
        """

    @abc.abstractmethod
    async def forget_published(self, run_ref_id: EntityId, through: RunEventId) -> None:
        """Throw away what happened up to an event, which somebody has saved."""

    @abc.abstractmethod
    async def note_follower(
        self, run_ref_id: EntityId, user_ref_id: EntityId, name: str, seconds: float
    ) -> None:
        """Say that a user follows a run, for so long unless this is said again.

        They can do so several times at once, each of which has a name.
        """

    @abc.abstractmethod
    async def forget_follower(
        self, run_ref_id: EntityId, user_ref_id: EntityId, name: str
    ) -> None:
        """Say that a user does not follow a run any more, at least not there."""

    @abc.abstractmethod
    async def find_followers(self, run_ref_id: EntityId) -> set[EntityId]:
        """The users who follow a run at the moment."""

    @abc.abstractmethod
    async def let_in(self, run_ref_id: EntityId) -> RunBusAccess:
        """Let the next worker of a run in, and the one before it out.

        With that it hears what the run is told, and says what happens in it. It can do
        nothing else.
        """

    @abc.abstractmethod
    async def keep_in(self, run_ref_id: EntityId) -> None:
        """Have a worker that was let in still be so, also if the bus forgot about it."""

    @abc.abstractmethod
    async def remove(self, run_ref_id: EntityId) -> None:
        """Throw away all that was said in a run. Its worker is not let in any more."""

    def _to_text(self, message: CompositeValue) -> str:
        """A message, in the form that is carried."""
        return json.dumps(self._codecs.db_encode(message), default=str)

    def _from_text(self, the_type: type[_MessageT], text: str | bytes) -> _MessageT:
        """A message that was carried."""
        return self._codecs.db_decode(the_type, json.loads(text))
