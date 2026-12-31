"""A timezone."""

from typing import cast

import pendulum
from jupiter.framework.errors import InputValidationError
from jupiter.framework.primitive import Primitive
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, value


@value
class Timezone(AtomicValue[str]):
    """A timezone, by its name in the IANA database."""

    the_timezone: str

    def __str__(self) -> str:
        """Transform this to a string version."""
        return self.the_timezone


class TimezoneDatabaseEncoder(PrimitiveAtomicValueDatabaseEncoder[Timezone]):
    """Encode to a database primitive."""

    def to_primitive(self, value: Timezone) -> Primitive:
        """Encode to a database primitive."""
        return value.the_timezone


class TimezoneDatabaseDecoder(PrimitiveAtomicValueDatabaseDecoder[Timezone]):
    """Decode from a database primitive."""

    def from_raw_str(self, value: str) -> Timezone:
        """Decode from a raw string."""
        timezone_str: str = value.strip()

        try:
            return Timezone(cast(str, pendulum.timezone(timezone_str).name))
        except ValueError as err:
            raise InputValidationError(f"Invalid timezone '{value}'") from err


UTC = Timezone("UTC")
