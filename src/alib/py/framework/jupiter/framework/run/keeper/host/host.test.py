"""Tests for where workers run."""

import inspect

from jupiter.framework.run.keeper.host.host import RunHost


def test_it_can_be_anywhere() -> None:
    """What looks after runs knows only what it has to do."""
    assert RunHost.__abstractmethods__ == {"start", "is_there", "stop", "close"}
    assert inspect.isabstract(RunHost)
