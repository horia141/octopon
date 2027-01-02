"""The ports of a program that has runs."""

from dataclasses import dataclass

from jupiter.framework.object_store.object_store import ObjectStore
from jupiter.framework.ports import DomainPorts
from jupiter.framework.run.bus.bus import RunBus


@dataclass(frozen=True)
class RunPorts(DomainPorts):
    """The ports of a program that has runs."""

    # Neither is there in a program that has nothing to do with runs.
    run_bus: RunBus | None = None
    object_store: ObjectStore | None = None

    def need_run_bus(self) -> RunBus:
        """What carries the messages of runs."""
        if self.run_bus is None:
            raise Exception("This program does not get to the messages of runs")
        return self.run_bus

    def need_object_store(self) -> ObjectStore:
        """What keeps what happened in runs."""
        if self.object_store is None:
            raise Exception("This program does not get to what happened in runs")
        return self.object_store
