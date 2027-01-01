"""What became of an invite."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class InviteStatus(EnumValue):
    """What became of an invite."""

    # It can be used.
    PENDING = "pending"
    # Somebody joined with it.
    USED = "used"
    # Nobody used it in time.
    EXPIRED = "expired"
    # An owner took it back.
    REVOKED = "revoked"
