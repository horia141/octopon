"""Something that a member said in a quick edit."""

from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.command_status import RunCommandStatus
from jupiter.framework.value import CompositeValue, value
from octopon.core.users.public import UserName


@value
class QuickEditMessage(CompositeValue):
    """Something that a member said in a quick edit, and whether the agent knows."""

    # The first one is 1, and has what should change.
    number: int
    said_by: UserName
    said_at: Timestamp
    kind: RunCommandKind
    # Empty if they stopped it.
    text: str
    # The question that it answers.
    question_id: str | None
    status: RunCommandStatus
