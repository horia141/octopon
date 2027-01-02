"""Use case for finding what is in a folder of an app."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.use_case_io import (
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.apps.root import App
from octopon.core.apps.sub.source.entry import SourceEntry
from octopon.core.apps.sub.source.path import SourcePath
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationReadonlyContext,
    OctoponOrganisationReadonlyUseCase,
)


@use_case_args
class FindAppFilesArgs(OctoponOrganisationArgs):
    """Find app files args."""

    app_ref_id: EntityId
    # The top one is the empty path.
    folder: SourcePath


@use_case_result
class FindAppFilesResult(UseCaseResultBase):
    """Find app files result."""

    # Folders first, and each by name.
    entries: list[SourceEntry]


class FindAppFilesUseCase(
    OctoponOrganisationReadonlyUseCase[FindAppFilesArgs, FindAppFilesResult]
):
    """Find the folders and files in a folder of an app, archived or not."""

    async def _execute(
        self, context: OctoponOrganisationReadonlyContext, args: FindAppFilesArgs
    ) -> FindAppFilesResult:
        """Execute the command's action."""
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            app = await self._load_in_organisation(uow, App, args.app_ref_id)
        return FindAppFilesResult(
            entries=await self._ports.need_app_source().list_folder(
                app.ready_source_key, args.folder
            )
        )
