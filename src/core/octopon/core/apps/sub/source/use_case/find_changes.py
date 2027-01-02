"""Use case for finding the changes to an app."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.use_case_io import (
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.apps.root import App
from octopon.core.apps.sub.source.change import SourceChange
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationReadonlyContext,
    OctoponOrganisationReadonlyUseCase,
)


@use_case_args
class FindAppChangesArgs(OctoponOrganisationArgs):
    """Find app changes args."""

    app_ref_id: EntityId
    # How many of them, as there can be very many.
    limit: int


@use_case_result
class FindAppChangesResult(UseCaseResultBase):
    """Find app changes result."""

    # The newest first.
    changes: list[SourceChange]
    # Whether there are older ones than these.
    has_more: bool


class FindAppChangesUseCase(
    OctoponOrganisationReadonlyUseCase[FindAppChangesArgs, FindAppChangesResult]
):
    """Find the latest changes to an app, archived or not."""

    async def _execute(
        self, context: OctoponOrganisationReadonlyContext, args: FindAppChangesArgs
    ) -> FindAppChangesResult:
        """Execute the command's action."""
        if args.limit < 1:
            raise InputValidationError("Expected a limit of at least one")
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            app = await self._load_in_organisation(uow, App, args.app_ref_id)
        # One more than what is asked for, to know if there is one.
        changes = await self._ports.need_app_source().find_changes(
            app.ready_source_key, limit=args.limit + 1
        )
        return FindAppChangesResult(
            changes=changes[: args.limit], has_more=len(changes) > args.limit
        )
