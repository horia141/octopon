"""Tests for who looks after a run."""

import inspect

from jupiter.framework.run.lease import RunLeaseRepository
from jupiter.framework.storage.repository import Repository


def test_it_is_up_to_the_storage_how_it_does_that() -> None:
    """A unit of work has it as it has any other."""
    assert issubclass(RunLeaseRepository, Repository)
    assert inspect.isabstract(RunLeaseRepository)
