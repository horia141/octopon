"""Whether somebody sees ThoughtForge light or dark."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class ColorScheme(EnumValue):
    """Whether somebody sees ThoughtForge light or dark, or as their device is."""

    SYSTEM = "system"
    LIGHT = "light"
    DARK = "dark"
