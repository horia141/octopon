"""Tests for the ports of a program that has runs."""

from unittest.mock import MagicMock

from jupiter.framework.ports import DomainPorts
from jupiter.framework.run.ports import RunPorts


def test_they_are_those_of_any_program_and_a_bus() -> None:
    """So all other use cases can have them too."""
    bus = MagicMock()
    ports = RunPorts(domain_storage_engine=MagicMock(), run_bus=bus)

    assert isinstance(ports, DomainPorts)
    assert ports.run_bus is bus
