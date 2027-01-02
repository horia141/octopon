"""Use case for loading what a quick edit changed."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.use_case import readonly_use_case
from jupiter.framework.use_case_io import (
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.apps.public import App, SourceFileDiff
from octopon.core.backend_blend import OctoponAgentBackend
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.stage import QuickEditStage
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationReadonlyContext,
    OctoponOrganisationReadonlyUseCase,
)


@use_case_args
class LoadQuickEditDiffArgs(OctoponOrganisationArgs):
    """Load quick edit diff args."""

    ref_id: EntityId


@use_case_result
class LoadQuickEditDiffResult(UseCaseResultBase):
    """Load quick edit diff result."""

    # None once it is over. What an accepted one changed is in the history of the app.
    files: list[SourceFileDiff]


@readonly_use_case(only_for_globally=OctoponAgentBackend.any_agent())
class LoadQuickEditDiffUseCase(
    OctoponOrganisationReadonlyUseCase[LoadQuickEditDiffArgs, LoadQuickEditDiffResult]
):
    """Load what is different from the app, as far as the agent finished."""

    async def _execute(
        self, context: OctoponOrganisationReadonlyContext, args: LoadQuickEditDiffArgs
    ) -> LoadQuickEditDiffResult:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            quick_edit = await self._load_in_organisation(uow, QuickEdit, args.ref_id)
            if quick_edit.stage not in QuickEditStage.not_over():
                return LoadQuickEditDiffResult(files=[])
            app = await self._load_in_organisation(uow, App, quick_edit.app_ref_id)
        return LoadQuickEditDiffResult(
            files=await self._ports.need_app_source().compare(
                app.source_key, quick_edit.branch
            )
        )
