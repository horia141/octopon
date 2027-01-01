"""What a change did to a file, line by line."""

from jupiter.framework.value import CompositeValue, value
from octopon.core.apps.sub.source.content import SourceContent
from octopon.core.apps.sub.source.file_change import SourceFileChange
from octopon.core.apps.sub.source.path import SourcePath


@value
class SourceFileDiff(CompositeValue):
    """What a change did to a file, line by line."""

    path: SourcePath
    # Where it was before, if it was moved.
    old_path: SourcePath | None
    change: SourceFileChange
    content: SourceContent
    # The parts that changed, as in a patch. Each starts with a line like `@@ -1,3 +1,4 @@`, and
    # then a line starts with `+`, `-` or a space. Empty if only where it is or what it may do
    # changed, and unless the content is text.
    lines: str
