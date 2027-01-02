"""Service for telling the agent of a quick edit something."""

from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.run import Run
from jupiter.framework.run.service.tell import TellRunService
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.service.lock import LockQuickEditService
from octopon.core.config import OctoponPorts


class TellQuickEditService:
    """Tells the agent of an open quick edit something, for one of the members."""

    _ports: Final[OctoponPorts]

    def __init__(self, ports: OctoponPorts) -> None:
        """Constructor."""
        self._ports = ports

    async def do_it(
        self,
        ctx: DomainContext,
        user_ref_id: EntityId,
        quick_edit: QuickEdit,
        kind: RunCommandKind,
        text: str = "",
        *,
        question_id: str | None = None,
        more_usd: float | None = None,
    ) -> None:
        """Save it, and then send it. It can cost this much more if it is at its limit."""
        tell_run = TellRunService(self._ports)
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            _, run = await LockQuickEditService().do_open(uow, quick_edit)
            if more_usd is not None:
                await uow.get_for(Run).save(run.let_cost_more(ctx, more_usd))
            await tell_run.save(
                uow,
                ctx,
                run_ref_id=run.ref_id,
                user_ref_id=user_ref_id,
                kind=kind,
                text=text,
                question_id=question_id,
            )
        await tell_run.send(run.ref_id)
