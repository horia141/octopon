"""What a copy of ThoughtForge is for."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class Env(EnumValue):
    """The environment of a copy of ThoughtForge, which says what it is for."""

    LOCAL = "local"
    STAGING = "staging"
    PRODUCTION = "production"

    @property
    def is_live(self) -> bool:
        """Whether others can reach it, and not just the developer whose machine it is on."""
        return self is not Env.LOCAL

    @property
    def is_development(self) -> bool:
        """Whether only those who work on ThoughtForge use it."""
        return self is not Env.PRODUCTION

    def __str__(self) -> str:
        """The name of the environment."""
        return self.value
