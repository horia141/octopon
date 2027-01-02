"""Service for finding the open quick edit of an app."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.storage.repository import DomainUnitOfWork
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.stage import QuickEditStage


class FindOpenQuickEditService:
    """Finds the open quick edit of an app, of which there is never more than one.

    Whoever does something because there is none locks the app first.
    """

    async def do_it(
        self, uow: DomainUnitOfWork, app_ref_id: EntityId
    ) -> QuickEdit | None:
        """The open one, or nothing. One that is being accepted still is."""
        found = await uow.get_for(QuickEdit).find_all_generic(
            app_ref_id=[app_ref_id], stage=QuickEditStage.not_over()
        )
        return found[0] if found else None
