"""What Apple calls somebody."""

from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, value


@value
class AppleSubjectId(AtomicValue[str]):
    """What Apple calls somebody, also when they change their name and address."""

    the_id: str

    def __str__(self) -> str:
        """Transform this to a string version."""
        return self.the_id


class AppleSubjectIdDatabaseEncoder(
    PrimitiveAtomicValueDatabaseEncoder[AppleSubjectId]
):
    """Encode to a database primitive."""

    def to_primitive(self, value: AppleSubjectId) -> str:
        """Encode to a database primitive."""
        return value.the_id


class AppleSubjectIdDatabaseDecoder(
    PrimitiveAtomicValueDatabaseDecoder[AppleSubjectId]
):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> AppleSubjectId:
        """Decode from a raw string."""
        return AppleSubjectId(primitive)
