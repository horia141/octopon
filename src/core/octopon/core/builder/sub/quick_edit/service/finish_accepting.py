"""Service for putting an accepted quick edit in its app."""

import logging
from typing import Final

from jupiter.framework.context import DomainContext
from jupiter.framework.errors import InputValidationError
from jupiter.framework.run.run import Run
from jupiter.framework.run.service.remove import RemoveRunService
from octopon.core.apps.public import App, SourceMovedError
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.service.lock import LockQuickEditService
from octopon.core.builder.sub.quick_edit.stage import QuickEditStage
from octopon.core.builder.sub.quick_edit.text import QuickEditText
from octopon.core.config import OctoponPorts
from octopon.core.users.public import User

LOGGER = logging.getLogger(__name__)


class FinishAcceptingService:
    """Puts a quick edit in its app that somebody accepted, after which it is over.

    We can be stopped after each step. So doing it again goes on from where it was, and does
    nothing if all of it is done.
    """

    _ports: Final[OctoponPorts]

    def __init__(self, ports: OctoponPorts) -> None:
        """Constructor."""
        self._ports = ports

    async def do_it(self, ctx: DomainContext, quick_edit: QuickEdit) -> QuickEdit:
        """Make it a change of the app, and give it as it is then.

        If the app is another one now, it is open again, and it says so.
        """
        source = self._ports.need_app_source()
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            quick_edit, run = await LockQuickEditService().do_it(uow, quick_edit)
            if quick_edit.stage != QuickEditStage.ACCEPTING:
                return quick_edit
            app = await uow.get_for(App).load_by_id(quick_edit.app_ref_id)
            user = await uow.get_for(User).load_by_id(
                quick_edit.started_by_user_ref_id, allow_archived=True
            )
            moved = False
            try:
                change_id = await source.accept(
                    app.source_key,
                    quick_edit.branch,
                    onto=quick_edit.based_on,
                    author=str(user.name),
                    message=_message(quick_edit.wish),
                    made_at=quick_edit.last_modified_time,
                )
            except SourceMovedError:
                moved = True
                quick_edit = quick_edit.give_up_accepting(ctx)
            else:
                quick_edit = quick_edit.finish_accepting(ctx, change_id)
                await uow.get_for(Run).save(run.end(ctx))
            await uow.get_for(QuickEdit).save(quick_edit)
        if moved:
            raise InputValidationError(
                "The app is not what this started from any more, so it cannot be accepted"
            )
        await self.tidy(app, quick_edit)
        return quick_edit

    async def tidy(self, app: App, quick_edit: QuickEdit) -> None:
        """Delete the files of one that is over, and what its agent remembers.

        What stays behind here is deleted once a day.
        """
        try:
            await RemoveRunService(self._ports).forget(quick_edit.run_ref_id)
            await self._ports.need_app_source().remove_branch(
                app.source_key, quick_edit.branch
            )
        except Exception:
            LOGGER.exception(
                "Could not delete the files of the quick edit %s", quick_edit.ref_id
            )


def _message(wish: QuickEditText) -> str:
    """What the history of the app says of it: what was asked, and who did it."""
    asked = str(wish).strip()
    parts = [wish.title, *([asked] if asked != wish.title else [])]
    return "\n\n".join([*parts, "An agent made this, in a quick edit."])
