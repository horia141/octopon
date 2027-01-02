"""What comes out of the agent of a quick edit."""

from jupiter.framework.value import CompositeValue, value
from octopon.core.apps.public import SourceBundle


@value
class QuickEditResult(CompositeValue):
    """What comes out of the agent of a quick edit, each time that it ends."""

    work: SourceBundle
