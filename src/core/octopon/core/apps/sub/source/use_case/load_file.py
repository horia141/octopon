"""Use case for loading a file of an app."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.use_case_io import (
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.apps.root import App
from octopon.core.apps.sub.source.file import SourceFile
from octopon.core.apps.sub.source.path import SourcePath
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationReadonlyContext,
    OctoponOrganisationReadonlyUseCase,
)


@use_case_args
class LoadAppFileArgs(OctoponOrganisationArgs):
    """Load app file args."""

    app_ref_id: EntityId
    path: SourcePath


@use_case_result
class LoadAppFileResult(UseCaseResultBase):
    """Load app file result."""

    file: SourceFile


class LoadAppFileUseCase(
    OctoponOrganisationReadonlyUseCase[LoadAppFileArgs, LoadAppFileResult]
):
    """Load a file of an app, archived or not, as it is now."""

    async def _execute(
        self, context: OctoponOrganisationReadonlyContext, args: LoadAppFileArgs
    ) -> LoadAppFileResult:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            app = await self._load_in_organisation(uow, App, args.app_ref_id)
        return LoadAppFileResult(
            file=await self._ports.need_app_source().read_file(
                app.ready_source_key, args.path
            )
        )
