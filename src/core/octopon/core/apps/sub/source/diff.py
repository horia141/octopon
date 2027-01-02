"""A change to the source of an app, with what it did to each file."""

from jupiter.framework.value import CompositeValue, value
from octopon.core.apps.sub.source.change import SourceChange
from octopon.core.apps.sub.source.file_diff import SourceFileDiff


@value
class SourceDiff(CompositeValue):
    """A change to the source of an app, with what it did to each file."""

    change: SourceChange
    files: list[SourceFileDiff]
