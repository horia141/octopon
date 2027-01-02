"""How far a run is."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class RunStatus(EnumValue):
    """How far a run is."""

    # There is something to do, and no worker is at it yet.
    QUEUED = "queued"
    WORKING = "working"
    # The agent asked something, and cannot go on without an answer.
    ASKING = "asking"
    # It is done with what it was told, and can be told more.
    IDLE = "idle"
    STOPPED = "stopped"
    AT_LIMIT = "at-limit"
    FAILED = "failed"
    # Nobody can tell it anything any more.
    ENDED = "ended"
