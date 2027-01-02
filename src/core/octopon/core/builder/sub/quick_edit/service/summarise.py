"""Service for what people see of quick edits."""

from collections.abc import Iterable, Sequence

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.run import Run
from jupiter.framework.run.status import RunStatus
from jupiter.framework.storage.repository import DomainUnitOfWork
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.stage import QuickEditStage
from octopon.core.builder.sub.quick_edit.summary import QuickEditSummary
from octopon.core.users.public import User, UserName


class SummariseQuickEditsService:
    """Puts together what people see of quick edits."""

    async def do_it(
        self, uow: DomainUnitOfWork, quick_edits: Sequence[QuickEdit]
    ) -> list[QuickEditSummary]:
        """That of each of them, in the same order."""
        runs = {
            run.ref_id: run
            for run in await uow.get_for(Run).find_all(
                filter_ref_ids=[it.run_ref_id for it in quick_edits]
            )
        }
        quick_edits = [
            # Somebody accepted or discarded it since it was loaded.
            (
                await uow.get_for(QuickEdit).load_by_id(it.ref_id)
                if it.stage == QuickEditStage.OPEN
                and runs[it.run_ref_id].status == RunStatus.ENDED
                else it
            )
            for it in quick_edits
        ]
        names = await self.find_names(
            uow, {it.started_by_user_ref_id for it in quick_edits}
        )
        return [
            QuickEditSummary.of(
                it, runs[it.run_ref_id], names[it.started_by_user_ref_id]
            )
            for it in quick_edits
        ]

    async def find_names(
        self, uow: DomainUnitOfWork, user_ref_ids: Iterable[EntityId]
    ) -> dict[EntityId, UserName]:
        """What people are called, also those who left."""
        users = await uow.get_for(User).find_all(
            allow_archived=True, filter_ref_ids=user_ref_ids
        )
        return {user.ref_id: user.name for user in users}
