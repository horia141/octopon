"""The name of an organisation."""

from jupiter.framework.base.entity_name import EntityName
from jupiter.framework.value import hashable_value


@hashable_value
class OrganisationName(EntityName):
    """The name of an organisation."""
