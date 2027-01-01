"""Something in a folder of the source of an app."""

from jupiter.framework.value import CompositeValue, value
from octopon.core.apps.sub.source.path import SourcePath


@value
class SourceEntry(CompositeValue):
    """Something in a folder of the source of an app: another folder, or a file."""

    path: SourcePath
    is_folder: bool
    # In bytes. None for a folder.
    size: int | None

    @property
    def sort_key(self) -> tuple[bool, str, str]:
        """Folders before files, and each by name, where capitals make no difference."""
        return (not self.is_folder, self.path.name.casefold(), self.path.name)
