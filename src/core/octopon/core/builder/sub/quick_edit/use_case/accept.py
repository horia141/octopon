"""Use case for accepting a quick edit."""

import logging

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.use_case import mutation_use_case
from jupiter.framework.use_case_io import (
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.apps.public import SourceChangeId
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

LOGGER = logging.getLogger(__name__)


@use_case_args
class AcceptQuickEditArgs(OctoponOrganisationArgs):
    """Accept quick edit args."""

    ref_id: EntityId


@use_case_result
class AcceptQuickEditResult(UseCaseResultBase):
    """Accept quick edit result."""

    # Not there if something went wrong. Then it is made later.
    change_id: SourceChangeId | None


@mutation_use_case(only_for_globally=OctoponAgentBackend.any_agent())
class AcceptQuickEditUseCase(
    OctoponOrganisationMutationUseCase[AcceptQuickEditArgs, AcceptQuickEditResult]
):
    """Make a quick edit one change of its app, after which it is over."""

    async def _perform_mutation(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: AcceptQuickEditArgs,
    ) -> AcceptQuickEditResult:
        """Execute the command's action."""
        ctx = context.domain_context
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            quick_edit = await self._load_in_organisation(uow, QuickEdit, args.ref_id)
            quick_edit, _ = await LockQuickEditService().do_at_rest(uow, quick_edit)
            quick_edit = await uow.get_for(QuickEdit).save(
                quick_edit.start_accepting(ctx)
            )

        # Once it is saved for sure. Whatever happens from here on, it is not lost.
        try:
            quick_edit = await FinishAcceptingService(self._ports).do_it(
                ctx, quick_edit
            )
        except InputValidationError:
            raise
        except Exception:
            LOGGER.exception("Could not accept the quick edit %s", quick_edit.ref_id)
        return AcceptQuickEditResult(change_id=quick_edit.change_id)
