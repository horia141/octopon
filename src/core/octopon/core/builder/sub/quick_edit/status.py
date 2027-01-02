"""How far a quick edit is."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class QuickEditStatus(EnumValue):
    """How far a quick edit is, as people see it."""

    # As many agents are working as the instance allows.
    WAITING = "waiting"
    WORKING = "working"
    ASKING = "asking"
    # The agent is done with what it was asked.
    READY = "ready"
    STOPPED = "stopped"
    AT_LIMIT = "at-limit"
    FAILED = "failed"
    ACCEPTED = "accepted"
    DISCARDED = "discarded"
