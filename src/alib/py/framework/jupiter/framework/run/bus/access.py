"""What a worker shows to get at the messages of its run."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class RunBusAccess:
    """What a worker shows to get at the messages of its run, and of no other."""

    user: str
    # Not in what is logged.
    password: str = field(repr=False)
