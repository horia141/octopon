"""Service for deleting what is left of quick edits."""

import logging
from typing import Final

from jupiter.framework.context import DomainContext
from jupiter.framework.run.service.remove import RemoveRunService
from octopon.core.apps.public import App, AppStatus
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.stage import QuickEditStage
from octopon.core.config import OctoponPorts

LOGGER = logging.getLogger(__name__)


class RemoveLeftOverQuickEditsService:
    """Deletes the quick edits of apps that are gone, and the files of those that are over."""

    _ports: Final[OctoponPorts]

    def __init__(self, ports: OctoponPorts) -> None:
        """Constructor."""
        self._ports = ports

    async def do_it(self, ctx: DomainContext) -> int:
        """Delete them, and say of how many quick edits nothing is left."""
        # In this order, as in between there can be a new app with a quick edit.
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            quick_edits = await uow.get_for(QuickEdit).find_all_generic()
            apps = await uow.get_for(App).find_all_generic(allow_archived=True)
        there = {app.ref_id for app in apps}
        removed = 0
        for quick_edit in quick_edits:
            remove_run = RemoveRunService(self._ports)
            # Each on its own, so that one that fails does not keep the others.
            try:
                if quick_edit.app_ref_id in there:
                    if quick_edit.stage not in QuickEditStage.not_over():
                        await remove_run.forget(quick_edit.run_ref_id)
                    continue
                await remove_run.do_it(ctx, quick_edit.run_ref_id)
                async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
                    await uow.get_for(QuickEdit).remove(ctx, quick_edit.ref_id)
                removed += 1
            except Exception:
                LOGGER.exception(
                    "Could not delete the quick edit %s", quick_edit.ref_id
                )
        for app in apps:
            try:
                await self._tidy(app)
            except Exception:
                LOGGER.exception("Could not tidy the source of the app %s", app.ref_id)
        return removed

    async def _tidy(self, app: App) -> None:
        if app.status != AppStatus.READY:
            return
        source = self._ports.need_app_source()
        # In this order. A quick edit is saved before it has a branch, so one that is not open
        # by then is over.
        branches = await source.find_branches(app.source_key)
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            quick_edits = await uow.get_for(QuickEdit).find_all_generic(
                app_ref_id=[app.ref_id], stage=QuickEditStage.not_over()
            )
        for branch in set(branches) - {it.branch for it in quick_edits}:
            await source.remove_branch(app.source_key, branch)
        await source.tidy(app.source_key)
