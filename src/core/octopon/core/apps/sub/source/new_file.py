"""A file to put in the source of an app."""

from jupiter.framework.realm.realm import only_in_realm
from jupiter.framework.value import CompositeValue, value
from octopon.core.apps.sub.source.path import SourcePath


@value
@only_in_realm()
class NewSourceFile(CompositeValue):
    """A file to put in the source of an app."""

    path: SourcePath
    content: bytes
    # As a script is.
    is_executable: bool = False
