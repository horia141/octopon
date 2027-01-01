"""The way that a push gets to a device."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class PushChannel(EnumValue):
    """The way that a push gets to a device. An app would have one of its own."""

    # The push service of the browser.
    WEB_PUSH = "web-push"
