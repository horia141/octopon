"""Something that only the use case of a run understands."""

import json
from typing import TypeVar

from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.realm import RealmCodecRegistry
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, CompositeValue, value

_CompositeValueT = TypeVar("_CompositeValueT", bound=CompositeValue)


@value
class RunPayload(AtomicValue[str]):
    """Something that only the use case of a run understands, as JSON.

    Runs are the same for every use case, and what their agents get and give is not. So
    what keeps and carries it does not look inside.
    """

    the_json: str

    def _validate(self) -> None:
        """Check that it is JSON."""
        try:
            json.loads(self.the_json)
        except ValueError as err:
            raise InputValidationError("Expected JSON") from err

    @staticmethod
    def pack(codecs: RealmCodecRegistry, what: CompositeValue) -> "RunPayload":
        """Put something in."""
        return RunPayload(json.dumps(codecs.db_encode(what), default=str))

    def unpack(
        self, codecs: RealmCodecRegistry, the_type: type[_CompositeValueT]
    ) -> _CompositeValueT:
        """Take it out again."""
        return codecs.db_decode(the_type, json.loads(self.the_json))


class RunPayloadDatabaseEncoder(PrimitiveAtomicValueDatabaseEncoder[RunPayload]):
    """Encode to a database primitive."""

    def to_primitive(self, value: RunPayload) -> str:
        """Encode to a database primitive."""
        return value.the_json


class RunPayloadDatabaseDecoder(PrimitiveAtomicValueDatabaseDecoder[RunPayload]):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> RunPayload:
        """Decode from a raw string."""
        return RunPayload(primitive)
