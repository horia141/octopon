"""What an app is for, in the words of those who build it."""

from typing import Final

from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, hashable_value

_MAX_LENGTH: Final[int] = 2000


@hashable_value
class AppDescription(AtomicValue[str]):
    """What an app is for, in the words of those who build it."""

    the_description: str

    def _validate(self) -> None:
        """Check that it says something, and is not too long."""
        if len(self.the_description) == 0:
            raise InputValidationError("Expected the description to be non-empty")
        if len(self.the_description) > _MAX_LENGTH:
            raise InputValidationError(
                f"Expected a description of at most {_MAX_LENGTH} characters"
            )

    def __str__(self) -> str:
        """The description."""
        return self.the_description


class AppDescriptionDatabaseEncoder(
    PrimitiveAtomicValueDatabaseEncoder[AppDescription]
):
    """Encode to a database primitive."""

    def to_primitive(self, value: AppDescription) -> str:
        """Encode to a database primitive."""
        return value.the_description


class AppDescriptionDatabaseDecoder(
    PrimitiveAtomicValueDatabaseDecoder[AppDescription]
):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> AppDescription:
        """Decode from a raw string."""
        return AppDescription(primitive.strip())
