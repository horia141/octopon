"""What a change did to a file."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class SourceFileChange(EnumValue):
    """What a change did to a file."""

    ADDED = "added"
    CHANGED = "changed"
    # It can have changed a bit too.
    MOVED = "moved"
    REMOVED = "removed"
