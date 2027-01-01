"""The version of a template."""

import re
from typing import Final

from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, hashable_value

_VERSION: Final[re.Pattern[str]] = re.compile(r"\d+\.\d+\.\d+")


@hashable_value
class AppTemplateVersion(AtomicValue[str]):
    """The version of a template, as in `1.2.3`. It goes up whenever the template changes."""

    the_version: str

    def _validate(self) -> None:
        """Check that it is a version."""
        if not _VERSION.fullmatch(self.the_version):
            raise InputValidationError("Expected a version like 1.2.3")

    def __str__(self) -> str:
        """The version."""
        return self.the_version


class AppTemplateVersionDatabaseEncoder(
    PrimitiveAtomicValueDatabaseEncoder[AppTemplateVersion]
):
    """Encode to a database primitive."""

    def to_primitive(self, value: AppTemplateVersion) -> str:
        """Encode to a database primitive."""
        return value.the_version


class AppTemplateVersionDatabaseDecoder(
    PrimitiveAtomicValueDatabaseDecoder[AppTemplateVersion]
):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> AppTemplateVersion:
        """Decode from a raw string."""
        return AppTemplateVersion(primitive)
