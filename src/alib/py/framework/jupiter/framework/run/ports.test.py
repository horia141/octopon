"""Tests for the ports of a program that has runs."""

from unittest.mock import MagicMock

import pytest
from jupiter.framework.ports import DomainPorts
from jupiter.framework.run.ports import RunPorts


def test_they_are_those_of_any_program_and_those_for_runs() -> None:
    """So all other use cases can have them too."""
    bus, object_store = MagicMock(), MagicMock()
    ports = RunPorts(
        domain_storage_engine=MagicMock(), run_bus=bus, object_store=object_store
    )

    assert isinstance(ports, DomainPorts)
    assert ports.need_run_bus() is bus
    assert ports.need_object_store() is object_store


def test_a_program_without_runs_does_not_get_to_them() -> None:
    """Asking for them is a mistake."""
    ports = RunPorts(domain_storage_engine=MagicMock())

    with pytest.raises(Exception, match="does not get to the messages of runs"):
        ports.need_run_bus()
    with pytest.raises(Exception, match="does not get to what happened in runs"):
        ports.need_object_store()
