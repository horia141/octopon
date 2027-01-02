"""The source of an app, or a part of it, as one file."""

import base64
import binascii
from typing import Final

from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, value

# Where what was done to an app is in a bundle that has it.
WORK_REF: Final[str] = "refs/work"
# In bytes, for all that was done to an app at once.
MAX_WORK_SIZE: Final[int] = 20 * 2**20


@value
class SourceBundle(AtomicValue[str]):
    """The source of an app, or what was done to it, as one file to send somewhere.

    It is a git bundle, written as letters so that it fits into a message.
    """

    the_letters: str

    def _validate(self) -> None:
        """Check that it is a file at all. What is in it is for git to say."""
        try:
            base64.b64decode(self.the_letters, validate=True)
        except (binascii.Error, ValueError) as err:
            raise InputValidationError("Expected a git bundle as base64") from err

    @staticmethod
    def from_bytes(content: bytes) -> "SourceBundle":
        """The one with this content."""
        return SourceBundle(base64.b64encode(content).decode())

    @staticmethod
    def of_work(content: bytes) -> "SourceBundle":
        """The one with this content, which has what was done to an app."""
        if len(content) > MAX_WORK_SIZE:
            raise InputValidationError(
                f"What was made takes more than {MAX_WORK_SIZE // 2**20} MB, which is too "
                "large to keep"
            )
        return SourceBundle.from_bytes(content)

    def to_bytes(self) -> bytes:
        """What is in the file."""
        return base64.b64decode(self.the_letters)


class SourceBundleDatabaseEncoder(PrimitiveAtomicValueDatabaseEncoder[SourceBundle]):
    """Encode to a database primitive."""

    def to_primitive(self, value: SourceBundle) -> str:
        """Encode to a database primitive."""
        return value.the_letters


class SourceBundleDatabaseDecoder(PrimitiveAtomicValueDatabaseDecoder[SourceBundle]):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> SourceBundle:
        """Decode from a raw string."""
        return SourceBundle(primitive)
