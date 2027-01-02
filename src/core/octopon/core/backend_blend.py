"""What an instance is put together from, where there is a choice."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class OctoponAuthProvider(EnumValue):
    """What people can sign in with."""

    LOCAL = "local"
    LOCAL_GOOGLE_APPLE = "local-google-apple"


@enum_value
class OctoponEmailVerificationStrategy(EnumValue):
    """Whether new users have to verify their email address before anything else."""

    NONE = "none"
    VERIFY = "verify"


@enum_value
class OctoponWebApiEmailSender(EnumValue):
    """What sends the codes that verify an email address."""

    NOOP = "noop"
    RESEND = "resend"


@enum_value
class OctoponAgentBackend(EnumValue):
    """What changes apps when somebody asks for it."""

    NOOP = "noop"
    PRETEND = "pretend"
    CLAUDE = "claude"

    @staticmethod
    def any_agent() -> list[EnumValue]:
        """All that do something, for the use cases that need one."""
        return [it for it in OctoponAgentBackend if it != OctoponAgentBackend.NOOP]


@enum_value
class OctoponNotificationsBackend(EnumValue):
    """Whether users can be reached on their devices."""

    NOOP = "noop"
    PUSH = "push"
