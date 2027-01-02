"""What the agent of a quick edit gets."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.value import CompositeValue, value
from octopon.core.apps.public import AppName, SourceBranch, SourceBundle
from octopon.core.builder.sub.quick_edit.text import QuickEditText


@value
class QuickEditBrief(CompositeValue):
    """What the agent of a quick edit gets."""

    quick_edit_ref_id: EntityId
    app_name: AppName
    wish: QuickEditText
    branch: SourceBranch
    # The app, with what was done to it so far. Each worker gets it when it starts, and it is not
    # kept with the run.
    source: SourceBundle | None
