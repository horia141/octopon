"""The place of an event in its run."""

import re
from functools import total_ordering
from typing import Final

from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, hashable_value

_ID: Final[re.Pattern[str]] = re.compile(r"(\d{1,15})-(\d{1,15})")


@hashable_value
@total_ordering
class RunEventId(AtomicValue[str]):
    """The place of an event in its run.

    Each worker that a run gets has the next epoch, and numbers what it says from 1. So
    all that a worker says comes after all that those before it said.
    """

    epoch: int
    seq: int

    @staticmethod
    def parse(raw: str) -> "RunEventId":
        """The id that somebody gives back, such as a browser that lost the connection."""
        match = _ID.fullmatch(raw)
        if match is None:
            raise InputValidationError("Expected the id of an event")
        return RunEventId(int(match[1]), int(match[2]))

    def __lt__(self, other: object) -> bool:
        """Whether this was said before the other one."""
        if not isinstance(other, RunEventId):
            return NotImplemented
        return (self.epoch, self.seq) < (other.epoch, other.seq)

    def __str__(self) -> str:
        """The id, in the form of those of a Redis stream."""
        return f"{self.epoch}-{self.seq}"


class RunEventIdDatabaseEncoder(PrimitiveAtomicValueDatabaseEncoder[RunEventId]):
    """Encode to a database primitive."""

    def to_primitive(self, value: RunEventId) -> str:
        """Encode to a database primitive."""
        return str(value)


class RunEventIdDatabaseDecoder(PrimitiveAtomicValueDatabaseDecoder[RunEventId]):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> RunEventId:
        """Decode from a raw string."""
        return RunEventId.parse(primitive)
