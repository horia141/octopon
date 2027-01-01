"""Why something was archived."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class OctoponArchivalReason(EnumValue):
    """Why something was archived."""

    # Somebody asked for it, about what is theirs.
    USER = "user"
    # An admin of the instance did it.
    ADMIN = "admin"
