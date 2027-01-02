"""What people build."""

import abc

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
from jupiter.framework.storage.repository import (
    EntityNotFoundError,
    LeafEntityRepository,
)
from jupiter.framework.update_action import UpdateAction
from octopon.core.apps.description import AppDescription
from octopon.core.apps.name import AppName
from octopon.core.apps.status import AppStatus
from octopon.core.apps.sub.source.app_source import SourceNotFoundError
from octopon.core.apps.sub.source.key import AppSourceKey
from octopon.core.apps.sub.template.name import AppTemplateName
from octopon.core.apps.sub.template.version import AppTemplateVersion


@entity("Organisation")
class App(LeafEntity):
    """What people build. It belongs to an organisation, and not to who created it."""

    organisation: ParentLink
    name: AppName
    description: AppDescription | None
    status: AppStatus
    # What it was made from, and which version of that.
    template: AppTemplateName
    template_version: AppTemplateVersion
    source_key: AppSourceKey

    @property
    def ready_source_key(self) -> AppSourceKey:
        """The key to look at its source with, which nobody can before it is ready."""
        if self.status != AppStatus.READY:
            raise SourceNotFoundError(f"The app {self.ref_id} is not ready")
        return self.source_key

    @staticmethod
    @create_entity_action
    def new_app(
        ctx: DomainContext,
        organisation_ref_id: EntityId,
        name: AppName,
        description: AppDescription | None,
        template: AppTemplateName,
        template_version: AppTemplateVersion,
    ) -> "App":
        """Create a new app, which is not ready before it has its source."""
        return App._create(
            ctx,
            organisation=ParentLink(organisation_ref_id),
            name=name,
            description=description,
            status=AppStatus.CREATING,
            template=template,
            template_version=template_version,
            source_key=AppSourceKey.new_key(),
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
    def start_from(
        self, ctx: DomainContext, template_version: AppTemplateVersion
    ) -> "App":
        """Say which version of its template it is about to be made from."""
        return self._new_version(ctx, template_version=template_version)

    @update_entity_action
    def mark_ready(self, ctx: DomainContext) -> "App":
        """Say that it has its source now."""
        return self._new_version(ctx, status=AppStatus.READY)

    @update_entity_action
    def restore(self, ctx: DomainContext) -> "App":
        """Bring it back from the archive, as it was."""
        return self._new_version(
            ctx, archived=False, archived_time=None, archival_reason=None
        )


class AppNotFoundError(EntityNotFoundError):
    """Error raised when an app does not exist."""


class AppRepository(LeafEntityRepository[App], abc.ABC):
    """A repository for apps."""

    @abc.abstractmethod
    async def lock(self, ref_id: EntityId) -> None:
        """Have others wait who want to lock it too, until this unit of work is done.

        What may not happen to an app at the same time, such as archiving it and starting to
        change it, does this first and then looks at what there is.
        """
