"""The way that a push gets to a device."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class PushChannel(EnumValue):
    """The way that a push gets to a device."""

    # The push service of the browser.
    WEB_PUSH = "web-push"
    # That of Apple, for our apps on iPhones, iPads and the Mac.
    APPLE = "apple"
    # That of Google for apps, for ours on Android.
    FIREBASE = "firebase"
