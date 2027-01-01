"""What a user may do on the instance."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class UserRole(EnumValue):
    """What a user may do on the instance.

    It has nothing to do with their role in an organisation. A use case says that it
    is for admins, as in `@mutation_use_case(UserRole.ADMIN)`.
    """

    STANDARD = "standard"
    # Looks after the accounts. There is no way back from this.
    ADMIN = "admin"
