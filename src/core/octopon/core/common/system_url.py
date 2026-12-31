"""An address of a page of ours, or of a service that we use."""

from urllib.parse import urlsplit

from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, value


@value
class SystemUrl(AtomicValue[str]):
    """An address of a page of ours, which can be on this machine, or of a service that we use."""

    the_url: str

    def __str__(self) -> str:
        """Transform this to a string version."""
        return self.the_url


class SystemUrlDatabaseEncoder(PrimitiveAtomicValueDatabaseEncoder[SystemUrl]):
    """Encode to a database primitive."""

    def to_primitive(self, value: SystemUrl) -> str:
        """Encode to a database primitive."""
        return value.the_url


class SystemUrlDatabaseDecoder(PrimitiveAtomicValueDatabaseDecoder[SystemUrl]):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> SystemUrl:
        """Decode from a raw string."""
        url = primitive.strip()
        try:
            parts = urlsplit(url)
        except ValueError as err:
            raise InputValidationError(f"Invalid address '{primitive}'") from err
        if parts.scheme not in ("http", "https") or not parts.hostname:
            raise InputValidationError(f"Invalid address '{primitive}'")
        return SystemUrl(url)
