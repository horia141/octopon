"""The id of a change to the source of an app."""

import re
from typing import Final

from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, hashable_value

_ID: Final[re.Pattern[str]] = re.compile(r"[0-9a-f]{40}")


@hashable_value
class SourceChangeId(AtomicValue[str]):
    """The id of a change to the source of an app, which is that of a commit."""

    the_id: str

    def _validate(self) -> None:
        """Check that it is a whole id, and no name or short form of one."""
        if not _ID.fullmatch(self.the_id):
            raise InputValidationError("Expected the id of a change")

    def __str__(self) -> str:
        """The id."""
        return self.the_id


class SourceChangeIdDatabaseEncoder(
    PrimitiveAtomicValueDatabaseEncoder[SourceChangeId]
):
    """Encode to a database primitive."""

    def to_primitive(self, value: SourceChangeId) -> str:
        """Encode to a database primitive."""
        return value.the_id


class SourceChangeIdDatabaseDecoder(
    PrimitiveAtomicValueDatabaseDecoder[SourceChangeId]
):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> SourceChangeId:
        """Decode from a raw string."""
        return SourceChangeId(primitive)
