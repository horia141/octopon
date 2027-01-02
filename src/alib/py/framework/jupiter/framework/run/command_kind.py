"""What somebody can have a run do."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class RunCommandKind(EnumValue):
    """What somebody can have a run do."""

    # The first one of each run. What the agent is told then comes from its use case.
    START = "start"
    SAY = "say"
    ANSWER = "answer"
    STOP = "stop"
