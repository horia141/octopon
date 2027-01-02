"""Deleting a run."""

from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.run.command import RunCommand
from jupiter.framework.run.lease import RunLeaseRepository
from jupiter.framework.run.ports import RunPorts
from jupiter.framework.run.run import Run, RunNotFoundError
from jupiter.framework.run.segment import RunSegmentRepository
from jupiter.framework.run.service.record import memory_folder


class RemoveRunService:
    """Deleting a run that is over, with all that is kept of it.

    Doing it again goes on from where it was, and does nothing if all of it is gone.
    """

    _ports: Final[RunPorts]

    def __init__(self, ports: RunPorts) -> None:
        """Constructor."""
        self._ports = ports

    async def forget(self, run_ref_id: EntityId) -> None:
        """Delete only what its agent remembers, which nobody needs once it is over."""
        await self._ports.need_object_store().remove_all(memory_folder(run_ref_id))

    async def do_it(self, ctx: DomainContext, run_ref_id: EntityId) -> None:
        """Delete it."""
        # The other way around, nobody would know of files that are left.
        await self._ports.need_object_store().remove_all(f"runs/{run_ref_id}")
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            try:
                await uow.get_for(Run).load_by_id(run_ref_id)
            except RunNotFoundError:
                return
            for command in await uow.get_for(RunCommand).find_all(run_ref_id):
                await uow.get_for(RunCommand).remove(ctx, command.ref_id)
            await uow.get(RunSegmentRepository).remove_all(run_ref_id)
            await uow.get(RunLeaseRepository).remove(run_ref_id)
            await uow.get_for(Run).remove(ctx, run_ref_id)
