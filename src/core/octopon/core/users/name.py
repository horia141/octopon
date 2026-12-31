"""The name of a user."""

from typing import Final

from jupiter.framework.base.entity_name import EntityName
from jupiter.framework.errors import InputValidationError
from jupiter.framework.value import hashable_value
from octopon.core.common.email_address import EmailAddress

# As much as there is room for in the database.
_MAX_LENGTH: Final[int] = 100


@hashable_value
class UserName(EntityName):
    """The name of a user."""

    def _validate(self) -> None:
        """Check that it is not too long."""
        if len(self.the_name) > _MAX_LENGTH:
            raise InputValidationError(
                f"Expected a name of at most {_MAX_LENGTH} characters"
            )

    @staticmethod
    def or_from_address(name: str, email_address: EmailAddress) -> "UserName":
        """What Google or Apple says that somebody is called, or the start of their address.

        They did not type it here, so one that is too long is cut instead of refused.
        """
        local_part = email_address.the_address.partition("@")[0]
        clean_name = " ".join(name.split()) or local_part
        return UserName(clean_name[:_MAX_LENGTH].strip())
