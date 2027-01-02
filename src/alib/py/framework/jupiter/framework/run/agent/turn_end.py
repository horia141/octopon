"""Why an agent is not working any more."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class AgentTurnEnd(EnumValue):
    """Why an agent is not working any more."""

    DONE = "done"
    STOPPED = "stopped"
    # Nobody answered for so long that its worker did not wait any more.
    ASKED = "asked"
    AT_LIMIT = "at-limit"
    FAILED = "failed"
