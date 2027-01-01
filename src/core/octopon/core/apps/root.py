"""What people build."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.entity import (
    LeafEntity,
    ParentLink,
    create_entity_action,
    entity,
    update_entity_action,
)
from jupiter.framework.errors import InputValidationError
from jupiter.framework.update_action import UpdateAction
from octopon.core.apps.description import AppDescription
from octopon.core.apps.name import AppName


@entity("Organisation")
class App(LeafEntity):
    """What people build. It belongs to an organisation, and not to who created it."""

    organisation: ParentLink
    name: AppName
    description: AppDescription | None

    @staticmethod
    @create_entity_action
    def new_app(
        ctx: DomainContext,
        organisation_ref_id: EntityId,
        name: AppName,
        description: AppDescription | None,
    ) -> "App":
        """Create a new app."""
        return App._create(
            ctx,
            organisation=ParentLink(organisation_ref_id),
            name=name,
            description=description,
        )

    @update_entity_action
    def update(
        self,
        ctx: DomainContext,
        name: UpdateAction[AppName],
        description: UpdateAction[AppDescription | None],
    ) -> "App":
        """Change what it is called and what it says about itself."""
        if self.archived:
            raise InputValidationError("Restore the app before you change it")
        return self._new_version(
            ctx,
            name=name.or_else(self.name),
            description=description.or_else(self.description),
        )

    @update_entity_action
    def restore(self, ctx: DomainContext) -> "App":
        """Bring it back from the archive, as it was."""
        return self._new_version(
            ctx, archived=False, archived_time=None, archival_reason=None
        )
