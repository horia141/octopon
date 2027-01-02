"""How far an app is."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class AppStatus(EnumValue):
    """Whether an app has its source yet."""

    # It is being made, or making it failed and is to be tried again.
    CREATING = "creating"
    READY = "ready"
