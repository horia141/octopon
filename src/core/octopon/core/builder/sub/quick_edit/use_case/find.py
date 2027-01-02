"""Use case for finding the quick edits of an app."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case import readonly_use_case
from jupiter.framework.use_case_io import (
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.apps.public import App
from octopon.core.backend_blend import OctoponAgentBackend
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.service.summarise import (
    SummariseQuickEditsService,
)
from octopon.core.builder.sub.quick_edit.stage import QuickEditStage
from octopon.core.builder.sub.quick_edit.summary import QuickEditSummary
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationReadonlyContext,
    OctoponTransactionalOrganisationReadOnlyUseCase,
)


@use_case_args
class FindQuickEditsArgs(OctoponOrganisationArgs):
    """Find quick edits args."""

    app_ref_id: EntityId


@use_case_result
class FindQuickEditsResult(UseCaseResultBase):
    """Find quick edits result."""

    # The open one, and then those that are over, the newest first.
    quick_edits: list[QuickEditSummary]


@readonly_use_case(only_for_globally=OctoponAgentBackend.any_agent())
class FindQuickEditsUseCase(
    OctoponTransactionalOrganisationReadOnlyUseCase[
        FindQuickEditsArgs, FindQuickEditsResult
    ]
):
    """Find the quick edits of an app, archived or not."""

    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponOrganisationReadonlyContext,
        args: FindQuickEditsArgs,
    ) -> FindQuickEditsResult:
        """Execute the command's action."""
        app = await self._load_in_organisation(uow, App, args.app_ref_id)
        quick_edits = await uow.get_for(QuickEdit).find_all_generic(
            app_ref_id=[app.ref_id]
        )
        quick_edits.sort(
            key=lambda it: (it.stage in QuickEditStage.not_over(), it.ref_id.as_int()),
            reverse=True,
        )
        return FindQuickEditsResult(
            quick_edits=await SummariseQuickEditsService().do_it(uow, quick_edits)
        )
