"""What the use cases reach the world through."""

from dataclasses import dataclass

from forge.core.health.database_check import DatabaseCheck
from jupiter.framework.ports import DomainPorts


@dataclass(frozen=True)
class ForgePorts(DomainPorts):
    """What the use cases reach the world through."""

    database_check: DatabaseCheck
