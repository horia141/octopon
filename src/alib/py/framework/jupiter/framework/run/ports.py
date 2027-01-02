"""The ports of a program that has runs."""

from dataclasses import dataclass

from jupiter.framework.ports import DomainPorts
from jupiter.framework.run.bus.bus import RunBus


@dataclass(frozen=True)
class RunPorts(DomainPorts):
    """The ports of a program that has runs."""

    run_bus: RunBus
