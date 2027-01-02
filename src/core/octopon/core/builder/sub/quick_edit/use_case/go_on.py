"""Use case for going on with a quick edit that reached its limit."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.run.command_kind import RunCommandKind
from jupiter.framework.use_case import mutation_use_case
from jupiter.framework.use_case_io import use_case_args
from octopon.core.backend_blend import OctoponAgentBackend
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.service.tell import TellQuickEditService
from octopon.core.builder.sub.quick_edit.text import QuickEditText
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponOrganisationMutationUseCase,
)


@use_case_args
class GoOnWithQuickEditArgs(OctoponOrganisationArgs):
    """Go on with quick edit args."""

    ref_id: EntityId
    # How to go on, if there is anything to say about that.
    text: QuickEditText | None


@mutation_use_case(only_for_globally=OctoponAgentBackend.any_agent())
class GoOnWithQuickEditUseCase(
    OctoponOrganisationMutationUseCase[GoOnWithQuickEditArgs, None]
):
    """Let a quick edit that reached its limit cost as much again."""

    async def _perform_mutation(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: GoOnWithQuickEditArgs,
    ) -> None:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            quick_edit = await self._load_in_organisation(uow, QuickEdit, args.ref_id)
        await TellQuickEditService(self._ports).do_it(
            context.domain_context,
            context.user.ref_id,
            quick_edit,
            RunCommandKind.SAY,
            "Go on" if args.text is None else str(args.text),
            more_usd=self._global_properties.quick_edit_cost_limit_usd,
        )
