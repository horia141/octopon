"""What whoever invites wants to say with an invite."""

from typing import Final

from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, hashable_value

_MAX_LENGTH: Final[int] = 500


@hashable_value
class InviteNote(AtomicValue[str]):
    """What whoever invites wants to say with an invite. Everybody with the link sees it."""

    the_note: str

    def _validate(self) -> None:
        """Check that it says something, and is not too long."""
        if len(self.the_note) == 0:
            raise InputValidationError("Expected the note to be non-empty")
        if len(self.the_note) > _MAX_LENGTH:
            raise InputValidationError(
                f"Expected a note of at most {_MAX_LENGTH} characters"
            )

    def __str__(self) -> str:
        """The note."""
        return self.the_note


class InviteNoteDatabaseEncoder(PrimitiveAtomicValueDatabaseEncoder[InviteNote]):
    """Encode to a database primitive."""

    def to_primitive(self, value: InviteNote) -> str:
        """Encode to a database primitive."""
        return value.the_note


class InviteNoteDatabaseDecoder(PrimitiveAtomicValueDatabaseDecoder[InviteNote]):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> InviteNote:
        """Decode from a raw string."""
        return InviteNote(primitive.strip())
