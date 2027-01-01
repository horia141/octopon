"""Where a file or folder is in the source of an app."""

from typing import Final

from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, hashable_value

_MAX_LENGTH: Final[int] = 4096


@hashable_value
class SourcePath(AtomicValue[str]):
    """Where a file or folder is in the source of an app, as in `src/main.py`.

    It starts at the top folder, which is the empty path.
    """

    the_path: str

    def _validate(self) -> None:
        """Check that it is a path, and that it stays in the source."""
        try:
            length = len(self.the_path.encode())
        except UnicodeEncodeError as err:
            raise InputValidationError("Expected a path that is text") from err
        if length > _MAX_LENGTH:
            raise InputValidationError(f"Expected a path of at most {_MAX_LENGTH}")
        if "\0" in self.the_path or (
            self.the_path
            and any(part in ("", ".", "..") for part in self.the_path.split("/"))
        ):
            raise InputValidationError("Expected a path like src/main.py")

    @staticmethod
    def top() -> "SourcePath":
        """The top folder."""
        return SourcePath("")

    @property
    def is_top(self) -> bool:
        """Whether it is the top folder."""
        return not self.the_path

    @property
    def name(self) -> str:
        """The last part, which is what the file or folder is called."""
        return self.the_path.rpartition("/")[2]

    def __str__(self) -> str:
        """The path."""
        return self.the_path


class SourcePathDatabaseEncoder(PrimitiveAtomicValueDatabaseEncoder[SourcePath]):
    """Encode to a database primitive."""

    def to_primitive(self, value: SourcePath) -> str:
        """Encode to a database primitive."""
        return value.the_path


class SourcePathDatabaseDecoder(PrimitiveAtomicValueDatabaseDecoder[SourcePath]):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> SourcePath:
        """Decode from a raw string."""
        return SourcePath(primitive)
