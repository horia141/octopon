"""Service for putting every accepted quick edit in its app."""

import logging
from typing import Final

from jupiter.framework.context import DomainContext
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.service.finish_accepting import (
    FinishAcceptingService,
)
from octopon.core.builder.sub.quick_edit.stage import QuickEditStage
from octopon.core.config import OctoponPorts

LOGGER = logging.getLogger(__name__)


class FinishAcceptingDoAllService:
    """Puts every quick edit in its app where that failed when somebody accepted it."""

    _ports: Final[OctoponPorts]

    def __init__(self, ports: OctoponPorts) -> None:
        """Constructor."""
        self._ports = ports

    async def do_it(self, ctx: DomainContext) -> int:
        """Do it, and say for how many."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            accepted = await uow.get_for(QuickEdit).find_all_generic(
                stage=[QuickEditStage.ACCEPTING]
            )
        finished = 0
        for quick_edit in accepted:
            # Each on its own, so that one that fails does not keep the others.
            try:
                await FinishAcceptingService(self._ports).do_it(ctx, quick_edit)
                finished += 1
            except Exception:
                LOGGER.exception(
                    "Could not accept the quick edit %s", quick_edit.ref_id
                )
        return finished
