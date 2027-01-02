"""Use case for loading all that a tool of an agent gave."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.run.service.follow import FollowRunService
from jupiter.framework.use_case import readonly_use_case
from jupiter.framework.use_case_io import (
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.backend_blend import OctoponAgentBackend
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationReadonlyContext,
    OctoponOrganisationReadonlyUseCase,
)


@use_case_args
class LoadQuickEditOutputArgs(OctoponOrganisationArgs):
    """Load quick edit output args."""

    ref_id: EntityId
    event_id: RunEventId


@use_case_result
class LoadQuickEditOutputResult(UseCaseResultBase):
    """Load quick edit output result."""

    output: str


@readonly_use_case(only_for_globally=OctoponAgentBackend.any_agent())
class LoadQuickEditOutputUseCase(
    OctoponOrganisationReadonlyUseCase[
        LoadQuickEditOutputArgs, LoadQuickEditOutputResult
    ]
):
    """Load all of something long, of which the conversation has only the start."""

    async def _execute(
        self, context: OctoponOrganisationReadonlyContext, args: LoadQuickEditOutputArgs
    ) -> LoadQuickEditOutputResult:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            quick_edit = await self._load_in_organisation(uow, QuickEdit, args.ref_id)
        follow_run = FollowRunService(self._ports, self._realm_codec_registry)
        return LoadQuickEditOutputResult(
            output=await follow_run.load_output(quick_edit.run_ref_id, args.event_id)
        )
