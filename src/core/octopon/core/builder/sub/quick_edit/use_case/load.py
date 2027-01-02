"""Use case for loading a quick edit."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case import readonly_use_case
from jupiter.framework.use_case_io import (
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.backend_blend import OctoponAgentBackend
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.service.summarise import (
    SummariseQuickEditsService,
)
from octopon.core.builder.sub.quick_edit.summary import QuickEditSummary
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationReadonlyContext,
    OctoponTransactionalOrganisationReadOnlyUseCase,
)


@use_case_args
class LoadQuickEditArgs(OctoponOrganisationArgs):
    """Load quick edit args."""

    ref_id: EntityId


@use_case_result
class LoadQuickEditResult(UseCaseResultBase):
    """Load quick edit result."""

    quick_edit: QuickEditSummary
    # How much more it can cost each time that somebody lets it go on at its limit.
    more_cost_usd: float


@readonly_use_case(only_for_globally=OctoponAgentBackend.any_agent())
class LoadQuickEditUseCase(
    OctoponTransactionalOrganisationReadOnlyUseCase[
        LoadQuickEditArgs, LoadQuickEditResult
    ]
):
    """Load how far a quick edit is. What is said in it comes from following it."""

    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponOrganisationReadonlyContext,
        args: LoadQuickEditArgs,
    ) -> LoadQuickEditResult:
        """Execute the command's action."""
        quick_edit = await self._load_in_organisation(uow, QuickEdit, args.ref_id)
        [summary] = await SummariseQuickEditsService().do_it(uow, [quick_edit])
        return LoadQuickEditResult(
            quick_edit=summary,
            more_cost_usd=self._global_properties.quick_edit_cost_limit_usd,
        )
