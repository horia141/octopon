"""Something that a run was told."""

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
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.run.command_status import RunCommandStatus


@entity("Run")
class RunCommand(LeafEntity):
    """Something that somebody told a run.

    It is saved with the request that says it, and only then sent to the worker.
    """

    run: ParentLink
    # The first one is 1. A worker knows by it what it was told already.
    number: int
    user_ref_id: EntityId
    kind: RunCommandKind
    # Empty for what says it all with its kind.
    text: str
    # The question that an answer is for.
    question_id: str | None
    status: RunCommandStatus

    @staticmethod
    @create_entity_action
    def new_run_command(
        ctx: DomainContext,
        run_ref_id: EntityId,
        number: int,
        user_ref_id: EntityId,
        kind: RunCommandKind,
        text: str,
        question_id: str | None,
    ) -> "RunCommand":
        """Tell a run something."""
        return RunCommand._create(
            ctx,
            name=NOT_USED_NAME,
            run=ParentLink(run_ref_id),
            number=number,
            user_ref_id=user_ref_id,
            kind=kind,
            text=text,
            question_id=question_id,
            status=RunCommandStatus.WAITING,
        )

    @update_entity_action
    def became(self, ctx: DomainContext, status: RunCommandStatus) -> "RunCommand":
        """Say what became of it."""
        return self._new_version(ctx, status=status)
