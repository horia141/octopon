"""Service for changing an open quick edit."""

from jupiter.framework.errors import InputValidationError
from jupiter.framework.run.run import Run, RunRepository
from jupiter.framework.storage.repository import DomainUnitOfWork
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.stage import QuickEditStage


class LockQuickEditService:
    """Has others wait who want to change a quick edit, or take over what its agent did.

    It is the run that is locked. What its agent does changes that first too.
    """

    async def do_it(
        self, uow: DomainUnitOfWork, quick_edit: QuickEdit
    ) -> tuple[QuickEdit, Run]:
        """The quick edit as it is once it is ours, and its run."""
        run = await uow.get(RunRepository).load_locked(quick_edit.run_ref_id)
        return await uow.get_for(QuickEdit).load_by_id(quick_edit.ref_id), run

    async def do_open(
        self, uow: DomainUnitOfWork, quick_edit: QuickEdit
    ) -> tuple[QuickEdit, Run]:
        """The same, if it is still open."""
        quick_edit, run = await self.do_it(uow, quick_edit)
        if quick_edit.stage != QuickEditStage.OPEN:
            raise InputValidationError("This quick edit is over")
        return quick_edit, run

    async def do_at_rest(
        self, uow: DomainUnitOfWork, quick_edit: QuickEdit
    ) -> tuple[QuickEdit, Run]:
        """The same, if the agent does nothing in it right now."""
        quick_edit, run = await self.do_open(uow, quick_edit)
        if run.is_at_it:
            raise InputValidationError("The agent is still at it. Stop it first")
        return quick_edit, run
