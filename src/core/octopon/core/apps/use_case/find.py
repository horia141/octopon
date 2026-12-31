"""Use case for finding the apps of an organisation."""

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
class FindAppsArgs(OctoponOrganisationArgs):
    """Find apps args."""

    allow_archived: bool


@use_case_result
class FindAppsResult(UseCaseResultBase):
    """Find apps result."""

    # By name.
    apps: list[App]


class FindAppsUseCase(
    OctoponTransactionalOrganisationReadOnlyUseCase[FindAppsArgs, FindAppsResult]
):
    """Find the apps of an organisation."""

    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponOrganisationReadonlyContext,
        args: FindAppsArgs,
    ) -> FindAppsResult:
        """Execute the command's action."""
        apps = await uow.get_for(App).find_all(
            context.organisation.ref_id, allow_archived=args.allow_archived
        )
        return FindAppsResult(
            apps=sorted(
                apps,
                # Two can have the same name.
                key=lambda app: (str(app.name).casefold(), app.ref_id.as_int()),
            )
        )
