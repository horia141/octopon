"""Use case for loading an app."""

from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case_io import (
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.apps.root import App
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationReadonlyContext,
    OctoponTransactionalOrganisationReadOnlyUseCase,
)


@use_case_args
class LoadAppArgs(OctoponOrganisationArgs):
    """Load app args."""

    ref_id: EntityId


@use_case_result
class LoadAppResult(UseCaseResultBase):
    """Load app result."""

    app: App


class LoadAppUseCase(
    OctoponTransactionalOrganisationReadOnlyUseCase[LoadAppArgs, LoadAppResult]
):
    """Load an app, archived or not."""

    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponOrganisationReadonlyContext,
        args: LoadAppArgs,
    ) -> LoadAppResult:
        """Execute the command's action."""
        return LoadAppResult(
            app=await self._load_in_organisation(uow, App, args.ref_id)
        )
