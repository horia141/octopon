"""Service for telling somebody how a quick edit is."""

from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.run.status import RunStatus
from octopon.core.apps.public import App
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.common.url_path import UrlPath
from octopon.core.config import OctoponPorts
from octopon.core.notifications.public import Notification, SendToUserService
from octopon.core.users.public import Membership

# It can show on a locked screen, so nothing of what was said is in there.
_TEXTS: Final[dict[RunStatus, str]] = {
    RunStatus.IDLE: "It is ready to look at",
    RunStatus.ASKING: "It has a question",
    RunStatus.AT_LIMIT: "It reached its limit",
    RunStatus.FAILED: "Something went wrong",
}
_EXPIRES_AFTER_MINS: Final[int] = 24 * 60


class NotifyOfQuickEditService:
    """Sends a notification about a quick edit to one of the members."""

    _ports: Final[OctoponPorts]

    def __init__(self, ports: OctoponPorts) -> None:
        """Constructor."""
        self._ports = ports

    async def do_it(
        self,
        ctx: DomainContext,
        quick_edit_ref_id: EntityId,
        status: RunStatus,
        user_ref_id: EntityId,
    ) -> None:
        """Send it to all of their devices, if they are still in the organisation."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            quick_edit = await uow.get_for(QuickEdit).load_by_id(quick_edit_ref_id)
            app = await uow.get_for(App).load_by_id(quick_edit.app_ref_id)
            organisation_ref_id = quick_edit.organisation.ref_id
            memberships = await uow.get_for(Membership).find_all_generic(
                parent_ref_id=organisation_ref_id, user_ref_id=[user_ref_id]
            )
        if not memberships:
            return
        await SendToUserService(
            self._ports.domain_storage_engine, self._ports.notification_sender
        ).do_it(
            ctx,
            user_ref_id,
            Notification(
                title=str(app.name),
                text=_TEXTS[status],
                path=UrlPath(
                    f"/app/organisations/{organisation_ref_id}/apps/{app.ref_id}"
                    f"/quick-edits/{quick_edit.ref_id}"
                ),
                expires_at=ctx.action_timestamp.add_minutes(_EXPIRES_AFTER_MINS),
            ),
        )
