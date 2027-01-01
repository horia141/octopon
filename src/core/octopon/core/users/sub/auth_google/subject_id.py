"""What Google calls somebody."""

from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, value


@value
class GoogleSubjectId(AtomicValue[str]):
    """What Google calls somebody, also when they change their name and address."""

    the_id: str

    def __str__(self) -> str:
        """Transform this to a string version."""
        return self.the_id


class GoogleSubjectIdDatabaseEncoder(
    PrimitiveAtomicValueDatabaseEncoder[GoogleSubjectId]
):
    """Encode to a database primitive."""

    def to_primitive(self, value: GoogleSubjectId) -> str:
        """Encode to a database primitive."""
        return value.the_id


class GoogleSubjectIdDatabaseDecoder(
    PrimitiveAtomicValueDatabaseDecoder[GoogleSubjectId]
):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> GoogleSubjectId:
        """Decode from a raw string."""
        return GoogleSubjectId(primitive)
