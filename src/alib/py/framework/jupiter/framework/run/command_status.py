"""What became of a command."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class RunCommandStatus(EnumValue):
    """What became of something that a run was told."""

    WAITING = "waiting"
    # The agent knows of it. If its worker dies now, the next one is told again.
    TAKEN = "taken"
    # The agent stopped before it got to it, and never will.
    DROPPED = "dropped"
    # The agent was done with it when it last ended its turn.
    DONE = "done"

    @property
    def is_open(self) -> bool:
        """Whether a new worker has to be told."""
        return self in (RunCommandStatus.WAITING, RunCommandStatus.TAKEN)
