"""How ThoughtForge looks for a user."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.context import DomainContext
from jupiter.framework.entity import (
    ParentLink,
    StubEntity,
    create_entity_action,
    entity,
    update_entity_action,
)
from jupiter.framework.update_action import UpdateAction
from octopon.core.users.sub.web_ui_settings.color_scheme import ColorScheme


@entity("User")
class WebUiSettings(StubEntity):
    """How ThoughtForge looks for a user, in every organisation and on every device."""

    user: ParentLink
    color_scheme: ColorScheme
    # Whether the menu shows words next to its icons, where there is room for that.
    use_expanded_rail: bool

    @staticmethod
    @create_entity_action
    def new_web_ui_settings(
        ctx: DomainContext, user_ref_id: EntityId
    ) -> "WebUiSettings":
        """Create what somebody new starts with."""
        return WebUiSettings._create(
            ctx,
            user=ParentLink(user_ref_id),
            color_scheme=ColorScheme.SYSTEM,
            use_expanded_rail=False,
        )

    @update_entity_action
    def update(
        self,
        ctx: DomainContext,
        color_scheme: UpdateAction[ColorScheme],
        use_expanded_rail: UpdateAction[bool],
    ) -> "WebUiSettings":
        """Change some of it."""
        return self._new_version(
            ctx,
            color_scheme=color_scheme.or_else(self.color_scheme),
            use_expanded_rail=use_expanded_rail.or_else(self.use_expanded_rail),
        )
