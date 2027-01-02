"""Whether a quick edit is still open."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class QuickEditStage(EnumValue):
    """Whether a quick edit is still open. How far its agent is says its run."""

    OPEN = "open"
    # Somebody accepted it, and it is about to be in the app.
    ACCEPTING = "accepting"
    ACCEPTED = "accepted"
    DISCARDED = "discarded"

    @staticmethod
    def not_over() -> list["QuickEditStage"]:
        """Those in which an app cannot have another one."""
        return [QuickEditStage.OPEN, QuickEditStage.ACCEPTING]
