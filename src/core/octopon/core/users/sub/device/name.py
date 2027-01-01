"""The name of a device."""

from typing import Final

from jupiter.framework.base.entity_name import EntityName
from jupiter.framework.errors import InputValidationError
from jupiter.framework.value import hashable_value

# As much as there is room for in the database.
_MAX_LENGTH: Final[int] = 100


@hashable_value
class DeviceName(EntityName):
    """The name of a device."""

    def _validate(self) -> None:
        """Check that it is not too long."""
        if len(self.the_name) > _MAX_LENGTH:
            raise InputValidationError(
                f"Expected a name of at most {_MAX_LENGTH} characters"
            )
