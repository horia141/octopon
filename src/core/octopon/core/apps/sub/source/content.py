"""Whether there is text to show."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class SourceContent(EnumValue):
    """Whether there is text to show of a file, or of what changed in it."""

    TEXT = "text"
    # Such as an image.
    NOT_TEXT = "not-text"
    TOO_LONG = "too-long"
