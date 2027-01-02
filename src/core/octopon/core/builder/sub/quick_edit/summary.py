"""What people see of a quick edit."""

from typing import Final

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.run.run import Run
from jupiter.framework.run.status import RunStatus
from jupiter.framework.value import CompositeValue, value
from octopon.core.apps.public import SourceChangeId
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.stage import QuickEditStage
from octopon.core.builder.sub.quick_edit.status import QuickEditStatus
from octopon.core.builder.sub.quick_edit.text import QuickEditText
from octopon.core.users.public import UserName

_WHILE_OPEN: Final[dict[RunStatus, QuickEditStatus]] = {
    RunStatus.QUEUED: QuickEditStatus.WAITING,
    RunStatus.WORKING: QuickEditStatus.WORKING,
    RunStatus.ASKING: QuickEditStatus.ASKING,
    RunStatus.IDLE: QuickEditStatus.READY,
    RunStatus.STOPPED: QuickEditStatus.STOPPED,
    RunStatus.AT_LIMIT: QuickEditStatus.AT_LIMIT,
    RunStatus.FAILED: QuickEditStatus.FAILED,
}


@value
class QuickEditSummary(CompositeValue):
    """What people see of a quick edit, but for what was said in it."""

    # Grows each time that something changes, to tell which of two is the newer one.
    version: int
    ref_id: EntityId
    app_ref_id: EntityId
    started_by: UserName
    created_time: Timestamp
    wish: QuickEditText
    status: QuickEditStatus
    # What went wrong, if something did.
    problem: str | None
    has_changes: bool
    change_id: SourceChangeId | None
    cost_usd: float
    cost_limit_usd: float

    @staticmethod
    def of(quick_edit: QuickEdit, run: Run, started_by: UserName) -> "QuickEditSummary":
        """What there is to see of this one."""
        match quick_edit.stage:
            case QuickEditStage.OPEN:
                status = _WHILE_OPEN[run.status]
            case QuickEditStage.DISCARDED:
                status = QuickEditStatus.DISCARDED
            case _:
                # If it is not in the app yet, it will be.
                status = QuickEditStatus.ACCEPTED
        return QuickEditSummary(
            version=quick_edit.version + run.version,
            ref_id=quick_edit.ref_id,
            app_ref_id=quick_edit.app_ref_id,
            started_by=started_by,
            created_time=quick_edit.created_time,
            wish=quick_edit.wish,
            status=status,
            problem=run.problem if status == QuickEditStatus.FAILED else None,
            has_changes=quick_edit.has_changes,
            change_id=quick_edit.change_id,
            cost_usd=run.cost_usd,
            cost_limit_usd=run.cost_limit_usd,
        )
