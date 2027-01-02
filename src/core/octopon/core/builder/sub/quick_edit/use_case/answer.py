"""Use case for answering a question in a quick edit."""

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
class AnswerQuickEditArgs(OctoponOrganisationArgs):
    """Answer quick edit args."""

    ref_id: EntityId
    question_id: str
    text: QuickEditText


@mutation_use_case(only_for_globally=OctoponAgentBackend.any_agent())
class AnswerQuickEditUseCase(
    OctoponOrganisationMutationUseCase[AnswerQuickEditArgs, None]
):
    """Answer what the agent asked."""

    async def _perform_mutation(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: AnswerQuickEditArgs,
    ) -> None:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            quick_edit = await self._load_in_organisation(uow, QuickEdit, args.ref_id)
        await TellQuickEditService(self._ports).do_it(
            context.domain_context,
            context.user.ref_id,
            quick_edit,
            RunCommandKind.ANSWER,
            str(args.text),
            question_id=args.question_id,
        )
