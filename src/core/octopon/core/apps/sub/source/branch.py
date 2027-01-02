"""Where work on an app is kept while nobody has accepted it."""

import re
from typing import Final

from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, hashable_value

# Much less than git allows, and none of it means anything to git.
_BRANCH: Final[re.Pattern[str]] = re.compile(r"[a-z][a-z-]*-[0-9]+")


@hashable_value
class SourceBranch(AtomicValue[str]):
    """Where work on an app is kept while nobody has accepted it, such as `quick-edit-12`."""

    the_branch: str

    def _validate(self) -> None:
        """Check that it is one of ours, which the main branch is not."""
        if not _BRANCH.fullmatch(self.the_branch):
            raise InputValidationError("Expected the name of a branch with a number")

    def __str__(self) -> str:
        """The name of the branch."""
        return self.the_branch


class SourceBranchDatabaseEncoder(PrimitiveAtomicValueDatabaseEncoder[SourceBranch]):
    """Encode to a database primitive."""

    def to_primitive(self, value: SourceBranch) -> str:
        """Encode to a database primitive."""
        return value.the_branch


class SourceBranchDatabaseDecoder(PrimitiveAtomicValueDatabaseDecoder[SourceBranch]):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> SourceBranch:
        """Decode from a raw string."""
        return SourceBranch(primitive)
