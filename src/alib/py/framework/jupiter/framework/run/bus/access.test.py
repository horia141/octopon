"""Tests for what a worker shows to get at the messages of its run."""

from jupiter.framework.run.bus.access import RunBusAccess


def test_the_password_does_not_get_into_logs() -> None:
    """Whoever reads them could be taken for the worker."""
    assert repr(RunBusAccess("run-7", "hush")) == "RunBusAccess(user='run-7')"
