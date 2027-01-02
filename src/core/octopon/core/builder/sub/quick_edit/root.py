"""One change to an app that an agent makes."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.base.entity_name import NOT_USED_NAME
from jupiter.framework.context import DomainContext
from jupiter.framework.entity import (
    LeafEntity,
    ParentLink,
    create_entity_action,
    entity,
    update_entity_action,
)
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.public import SourceBranch, SourceChangeId
from octopon.core.builder.sub.quick_edit.stage import QuickEditStage
from octopon.core.builder.sub.quick_edit.text import QuickEditText


@entity("Organisation")
class QuickEdit(LeafEntity):
    """One change to an app that an agent makes.

    It belongs to the app, and not to who started it. What is said and done in it is in its run,
    and the files are on a branch of the source of the app.
    """

    organisation: ParentLink
    app_ref_id: EntityId
    run_ref_id: EntityId
    started_by_user_ref_id: EntityId
    # What should change, as whoever started it said it.
    wish: QuickEditText
    stage: QuickEditStage
    # The last change of the app at the start.
    based_on: SourceChangeId
    # Whether anything is different from the app, as far as the agent finished.
    has_changes: bool
    # What it became in the app.
    change_id: SourceChangeId | None

    @property
    def branch(self) -> SourceBranch:
        """Where its files are, in the source of its app."""
        return SourceBranch(f"quick-edit-{self.ref_id}")

    @staticmethod
    @create_entity_action
    def new_quick_edit(
        ctx: DomainContext,
        organisation_ref_id: EntityId,
        app_ref_id: EntityId,
        run_ref_id: EntityId,
        started_by_user_ref_id: EntityId,
        wish: QuickEditText,
        based_on: SourceChangeId,
    ) -> "QuickEdit":
        """Start one."""
        return QuickEdit._create(
            ctx,
            name=NOT_USED_NAME,
            organisation=ParentLink(organisation_ref_id),
            app_ref_id=app_ref_id,
            run_ref_id=run_ref_id,
            started_by_user_ref_id=started_by_user_ref_id,
            wish=wish,
            stage=QuickEditStage.OPEN,
            based_on=based_on,
            has_changes=False,
            change_id=None,
        )

    @update_entity_action
    def take_over(self, ctx: DomainContext, has_changes: bool) -> "QuickEdit":
        """Say that there is more that the agent finished."""
        return self._new_version(ctx, has_changes=has_changes)

    @update_entity_action
    def start_accepting(self, ctx: DomainContext) -> "QuickEdit":
        """Say that it will be in the app, whatever happens."""
        if not self.has_changes:
            raise InputValidationError("Nothing changed yet that you could accept")
        return self._new_version(ctx, stage=QuickEditStage.ACCEPTING)

    @update_entity_action
    def finish_accepting(
        self, ctx: DomainContext, change_id: SourceChangeId
    ) -> "QuickEdit":
        """Say that it is in the app."""
        return self._new_version(
            ctx, stage=QuickEditStage.ACCEPTED, change_id=change_id
        )

    @update_entity_action
    def give_up_accepting(self, ctx: DomainContext) -> "QuickEdit":
        """Say that it cannot be in the app, and is open as before."""
        return self._new_version(ctx, stage=QuickEditStage.OPEN)

    @update_entity_action
    def discard(self, ctx: DomainContext) -> "QuickEdit":
        """Say that nobody wants it."""
        return self._new_version(ctx, stage=QuickEditStage.DISCARDED)
