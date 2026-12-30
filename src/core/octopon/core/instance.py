"""One running copy of ThoughtForge."""

import re
from typing import Final

from jupiter.framework.errors import InputValidationError
from jupiter.framework.primitive import Primitive
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, hashable_value

# The tasks that run instances ask for the same.
_INSTANCE: Final[re.Pattern[str]] = re.compile(r"[a-z0-9][a-z0-9-]*")


@hashable_value
class Instance(AtomicValue[str]):
    """The name of one running copy of ThoughtForge, with data of its own."""

    the_instance: str

    def _validate(self) -> None:
        """What is in `Config.global` is not a name, so that everybody has to give one."""
        if not _INSTANCE.fullmatch(self.the_instance):
            raise InputValidationError(
                "An instance is named with small letters, digits and dashes, "
                f"and not '{self.the_instance}'"
            )

    def __str__(self) -> str:
        """The name of the instance."""
        return self.the_instance


class InstanceDatabaseEncoder(PrimitiveAtomicValueDatabaseEncoder[Instance]):
    """How it is kept in the database."""

    def to_primitive(self, value: Instance) -> Primitive:
        """As its name."""
        return value.the_instance


class InstanceDatabaseDecoder(PrimitiveAtomicValueDatabaseDecoder[Instance]):
    """How it is read from the database."""

    def from_raw_str(self, primitive: str) -> Instance:
        """From its name."""
        return Instance(primitive)
