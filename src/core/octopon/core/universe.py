"""Who runs a copy of ThoughtForge."""

import re
from typing import Final

from jupiter.framework.errors import InputValidationError
from jupiter.framework.primitive import Primitive
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, hashable_value

_UNIVERSE: Final[re.Pattern[str]] = re.compile(r"[a-z0-9]+([.-][a-z0-9]+)*")


@hashable_value
class Universe(AtomicValue[str]):
    """ThoughtForge as one organisation runs it, which shares nothing with another.

    It is `dev` on the machine of a developer, and `thoughtforge` where we host it. One that
    somebody else hosts is named after its domain.
    """

    the_universe: str

    def _validate(self) -> None:
        """Only what can be in a domain, as it becomes a part of other names."""
        if not _UNIVERSE.fullmatch(self.the_universe):
            raise InputValidationError(
                "A universe is named with small letters, digits, dashes and dots, "
                f"and not '{self.the_universe}'"
            )

    def __str__(self) -> str:
        """The name of the universe."""
        return self.the_universe


class UniverseDatabaseEncoder(PrimitiveAtomicValueDatabaseEncoder[Universe]):
    """How it is kept in the database."""

    def to_primitive(self, value: Universe) -> Primitive:
        """As its name."""
        return value.the_universe


class UniverseDatabaseDecoder(PrimitiveAtomicValueDatabaseDecoder[Universe]):
    """How it is read from the database."""

    def from_raw_str(self, primitive: str) -> Universe:
        """From its name."""
        return Universe(primitive)
