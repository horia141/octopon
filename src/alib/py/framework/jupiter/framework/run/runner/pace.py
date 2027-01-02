"""How fast a worker does what it does by the clock."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RunPace:
    """How fast a worker does what it does by the clock, in seconds."""

    # Between two times that it says something. What the agent writes meanwhile goes together.
    between_batches: float = 0.05
    # How often it says that it is there, and looks whether something got lost.
    between_signs: float = 5
    # How long it waits for something to do before it leaves.
    idle: float = 600
    # How long it waits for what it said to be saved, when it leaves.
    until_saved: float = 30
    # Before it tries again after the bus could not be reached.
    before_retry: float = 1
