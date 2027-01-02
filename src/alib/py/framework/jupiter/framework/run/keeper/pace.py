"""How fast what looks after runs does things by the clock."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RunKeeperPace:
    """How fast what looks after runs does things by the clock, in seconds."""

    # Between two times that it looks which runs there are.
    between_looks: float = 1
    # How long it has a run for. It says that it is still there three times in that time.
    lease: float = 30
    # How long something that was said can wait for more to be saved together with it.
    until_saved: float = 2
    # How often it checks that a worker is there, and tells it again what it did not take.
    between_checks: float = 5
    # After this long without a word, a worker counts as gone.
    until_silent: float = 60
    # How long the agent has to stop when it is told to, before its worker is.
    until_stopped: float = 30
    # How often it looks for workers that no run has any more.
    between_cleanups: float = 60
    # Before it tries again after something went wrong.
    before_retry: float = 1
