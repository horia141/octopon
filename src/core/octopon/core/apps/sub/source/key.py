"""The key that the source of an app is kept under."""

import uuid

from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, hashable_value


@hashable_value
class AppSourceKey(AtomicValue[str]):
    """The key that the source of an app is kept under.

    It is random, and not the id of the app. Ids start again in a database that was
    cleared, and an app would get the source that another one has left behind.
    """

    the_key: str

    def _validate(self) -> None:
        """Check that it is a key, written the one way that we write them."""
        try:
            is_key = str(uuid.UUID(self.the_key)) == self.the_key
        except ValueError:
            is_key = False
        if not is_key:
            raise InputValidationError("Expected the key of the source of an app")

    @staticmethod
    def new_key() -> "AppSourceKey":
        """A new one."""
        return AppSourceKey(str(uuid.uuid4()))

    def __str__(self) -> str:
        """The key."""
        return self.the_key


class AppSourceKeyDatabaseEncoder(PrimitiveAtomicValueDatabaseEncoder[AppSourceKey]):
    """Encode to a database primitive."""

    def to_primitive(self, value: AppSourceKey) -> str:
        """Encode to a database primitive."""
        return value.the_key


class AppSourceKeyDatabaseDecoder(PrimitiveAtomicValueDatabaseDecoder[AppSourceKey]):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> AppSourceKey:
        """Decode from a raw string."""
        return AppSourceKey(primitive)
