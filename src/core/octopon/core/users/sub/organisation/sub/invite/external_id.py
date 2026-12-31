"""The id that the link of an invite has."""

import uuid

from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, hashable_value


@hashable_value
class InviteExternalId(AtomicValue[str]):
    """The id that the link of an invite has. It is random, so nobody can guess it."""

    the_id: str

    def _validate(self) -> None:
        """Check that it is an id."""
        try:
            uuid.UUID(self.the_id)
        except ValueError as err:
            raise InputValidationError("Expected the id of an invite") from err

    @staticmethod
    def new_external_id() -> "InviteExternalId":
        """A new one."""
        return InviteExternalId(str(uuid.uuid4()))

    def __str__(self) -> str:
        """The id."""
        return self.the_id


class InviteExternalIdDatabaseEncoder(
    PrimitiveAtomicValueDatabaseEncoder[InviteExternalId]
):
    """Encode to a database primitive."""

    def to_primitive(self, value: InviteExternalId) -> str:
        """Encode to a database primitive."""
        return value.the_id


class InviteExternalIdDatabaseDecoder(
    PrimitiveAtomicValueDatabaseDecoder[InviteExternalId]
):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> InviteExternalId:
        """Decode from a raw string."""
        return InviteExternalId(primitive.strip().lower())
