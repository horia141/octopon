"""A way to sign in."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class UserAuthMethod(EnumValue):
    """A way to sign in."""

    LOCAL = "local"
    GOOGLE = "google"
    APPLE = "apple"
