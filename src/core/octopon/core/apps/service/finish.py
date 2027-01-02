"""Service for making the source of an app."""

from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from octopon.core.apps.root import App
from octopon.core.apps.status import AppStatus
from octopon.core.apps.sub.template.version import AppTemplateVersion
from octopon.core.config import OctoponPorts


class FinishAppService:
    """Makes the source of an app that is saved already, after which it is ready.

    We can be stopped after each step. So doing it again goes on from where it was, and does
    nothing if all of it is done.
    """

    _ports: Final[OctoponPorts]

    def __init__(self, ports: OctoponPorts) -> None:
        """Constructor."""
        self._ports = ports

    async def do_it(self, ctx: DomainContext, app: App) -> App:
        """Make what is missing of it. Gives the app as it is then."""
        source = self._ports.need_app_source()
        if app.status == AppStatus.READY:
            return app

        # If it is there, it was made from the version that the app knows.
        if not await source.exists(app.source_key):
            templates = self._ports.need_app_templates()
            template = templates.load(app.template)
            if app.template_version != template.version:
                app = await self._start_from(ctx, app.ref_id, template.version)
            await source.create(
                app.source_key,
                templates.files_for(app.template, app.name),
                message=f"Start from {template.title} {template.version}",
                created_at=ctx.action_timestamp,
            )
        return await self._mark_ready(ctx, app.ref_id)

    async def _start_from(
        self, ctx: DomainContext, ref_id: EntityId, version: AppTemplateVersion
    ) -> App:
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            app = await uow.get_for(App).load_by_id(ref_id, allow_archived=True)
            return await uow.get_for(App).save(app.start_from(ctx, version))

    async def _mark_ready(self, ctx: DomainContext, ref_id: EntityId) -> App:
        # As it is now. Somebody may have changed or even deleted it in the meantime.
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            app = await uow.get_for(App).load_by_id(ref_id, allow_archived=True)
            return await uow.get_for(App).save(app.mark_ready(ctx))
