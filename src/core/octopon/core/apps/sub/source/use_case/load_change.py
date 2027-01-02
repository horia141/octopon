"""Use case for loading a change to an app."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.use_case_io import (
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.apps.root import App
from octopon.core.apps.sub.source.change_id import SourceChangeId
from octopon.core.apps.sub.source.diff import SourceDiff
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationReadonlyContext,
    OctoponOrganisationReadonlyUseCase,
)


@use_case_args
class LoadAppChangeArgs(OctoponOrganisationArgs):
    """Load app change args."""

    app_ref_id: EntityId
    change_id: SourceChangeId


@use_case_result
class LoadAppChangeResult(UseCaseResultBase):
    """Load app change result."""

    diff: SourceDiff


class LoadAppChangeUseCase(
    OctoponOrganisationReadonlyUseCase[LoadAppChangeArgs, LoadAppChangeResult]
):
    """Load a change to an app, archived or not, with what it did to each file."""

    async def _execute(
        self, context: OctoponOrganisationReadonlyContext, args: LoadAppChangeArgs
    ) -> LoadAppChangeResult:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            app = await self._load_in_organisation(uow, App, args.app_ref_id)
        return LoadAppChangeResult(
            diff=await self._ports.need_app_source().load_change(
                app.ready_source_key, args.change_id
            )
        )
