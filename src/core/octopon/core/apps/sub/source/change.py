"""A change to the source of an app."""

from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.value import CompositeValue, value
from octopon.core.apps.sub.source.change_id import SourceChangeId


@value
class SourceChange(CompositeValue):
    """A change to the source of an app: who made it, when, and why."""

    id: SourceChangeId
    author: str
    made_at: Timestamp
    # Why, in one line, and then whatever else there is to say about it.
    title: str
    text: str
