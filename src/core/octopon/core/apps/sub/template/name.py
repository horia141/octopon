"""The name of a template, for us."""

import re
from typing import Final

from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, hashable_value

_NAME: Final[re.Pattern[str]] = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


@hashable_value
class AppTemplateName(AtomicValue[str]):
    """The name of a template, for us: that of its folder. People see its title."""

    the_name: str

    def _validate(self) -> None:
        """Check that it is a name."""
        if not _NAME.fullmatch(self.the_name):
            raise InputValidationError("Expected the name of a template")

    def __str__(self) -> str:
        """The name."""
        return self.the_name


class AppTemplateNameDatabaseEncoder(
    PrimitiveAtomicValueDatabaseEncoder[AppTemplateName]
):
    """Encode to a database primitive."""

    def to_primitive(self, value: AppTemplateName) -> str:
        """Encode to a database primitive."""
        return value.the_name


class AppTemplateNameDatabaseDecoder(
    PrimitiveAtomicValueDatabaseDecoder[AppTemplateName]
):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> AppTemplateName:
        """Decode from a raw string."""
        return AppTemplateName(primitive)
