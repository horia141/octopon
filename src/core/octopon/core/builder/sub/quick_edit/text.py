"""Something that a member says in a quick edit."""

from typing import Final

from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, hashable_value

_MAX_LENGTH: Final[int] = 10_000
_MAX_TITLE_LENGTH: Final[int] = 80


@hashable_value
class QuickEditText(AtomicValue[str]):
    """Something that a member says in a quick edit, such as what should change."""

    the_text: str

    def _validate(self) -> None:
        """Check that it says something, and is not too long."""
        if len(self.the_text.strip()) == 0:
            raise InputValidationError("Expected you to say something")
        if len(self.the_text) > _MAX_LENGTH:
            raise InputValidationError(
                f"Expected a text of at most {_MAX_LENGTH} characters"
            )
        if "\0" in self.the_text:
            raise InputValidationError("Expected a text without control characters")

    def __str__(self) -> str:
        """The text."""
        return self.the_text

    @property
    def title(self) -> str:
        """The start of it, in one line."""
        first_line = " ".join(self.the_text.strip().splitlines()[0].split())
        if len(first_line) <= _MAX_TITLE_LENGTH:
            return first_line
        return f"{first_line[:_MAX_TITLE_LENGTH].rsplit(' ', 1)[0]}…"


class QuickEditTextDatabaseEncoder(PrimitiveAtomicValueDatabaseEncoder[QuickEditText]):
    """Encode to a database primitive."""

    def to_primitive(self, value: QuickEditText) -> str:
        """Encode to a database primitive."""
        return value.the_text


class QuickEditTextDatabaseDecoder(PrimitiveAtomicValueDatabaseDecoder[QuickEditText]):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> QuickEditText:
        """Decode from a raw string."""
        return QuickEditText(primitive.strip())
