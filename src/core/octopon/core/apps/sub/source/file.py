"""A file in the source of an app."""

from typing import Final

from jupiter.framework.value import CompositeValue, value
from octopon.core.apps.sub.source.content import SourceContent
from octopon.core.apps.sub.source.path import SourcePath

# In bytes. What is longer is not shown, as nobody reads it and a browser gets slow.
MAX_TEXT_SIZE: Final[int] = 512 * 1024


@value
class SourceFile(CompositeValue):
    """A file in the source of an app, with its text if it has some to show."""

    path: SourcePath
    # In bytes.
    size: int
    content: SourceContent
    # Empty unless the content is text.
    text: str

    @staticmethod
    def from_bytes(path: SourcePath, raw: bytes) -> "SourceFile":
        """A file that has this in it."""
        text = ""
        content = SourceContent.NOT_TEXT
        # Text has no zeros in it, and an image nearly always does.
        if b"\0" not in raw:
            try:
                text = raw.decode()
                content = SourceContent.TEXT
            except UnicodeDecodeError:
                pass
        return SourceFile(path=path, size=len(raw), content=content, text=text)

    @staticmethod
    def too_long(path: SourcePath, size: int) -> "SourceFile":
        """A file that is too long to show."""
        return SourceFile(path=path, size=size, content=SourceContent.TOO_LONG, text="")
