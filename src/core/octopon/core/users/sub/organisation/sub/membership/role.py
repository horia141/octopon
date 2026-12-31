"""What a member may do in their organisation."""

from jupiter.framework.value import EnumValue, enum_value


@enum_value
class OrganisationRole(EnumValue):
    """What a member may do in their organisation.

    A use case says which one it needs, as in `@mutation_use_case(OrganisationRole.OWNER)`.
    """

    # Works on the apps, and sees who else is there.
    MEMBER = "member"
    # Also decides who is in the organisation, and deletes apps.
    OWNER = "owner"

    def is_enough_for(self, needed: "OrganisationRole") -> bool:
        """Whether who has this role may do what needs the other. An owner may do it all."""
        return self in (OrganisationRole.OWNER, needed)
