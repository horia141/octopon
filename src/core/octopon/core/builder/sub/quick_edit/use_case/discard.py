"""Use case for discarding a quick edit."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.run.run import Run
from jupiter.framework.use_case import mutation_use_case
from jupiter.framework.use_case_io import use_case_args
from octopon.core.apps.public import App
from octopon.core.backend_blend import OctoponAgentBackend
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.service.finish_accepting import (
    FinishAcceptingService,
)
from octopon.core.builder.sub.quick_edit.service.lock import LockQuickEditService
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponOrganisationMutationUseCase,
)


@use_case_args
class DiscardQuickEditArgs(OctoponOrganisationArgs):
    """Discard quick edit args."""

    ref_id: EntityId


@mutation_use_case(only_for_globally=OctoponAgentBackend.any_agent())
class DiscardQuickEditUseCase(
    OctoponOrganisationMutationUseCase[DiscardQuickEditArgs, None]
):
    """Delete the files of a quick edit, after which it is over. What was said in it stays."""

    async def _perform_mutation(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: DiscardQuickEditArgs,
    ) -> None:
        """Execute the command's action."""
        ctx = context.domain_context
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            quick_edit = await self._load_in_organisation(uow, QuickEdit, args.ref_id)
            quick_edit, run = await LockQuickEditService().do_at_rest(uow, quick_edit)
            app = await self._load_in_organisation(uow, App, quick_edit.app_ref_id)
            await uow.get_for(QuickEdit).save(quick_edit.discard(ctx))
            await uow.get_for(Run).save(run.end(ctx))
        await FinishAcceptingService(self._ports).remove_branch(app, quick_edit)
