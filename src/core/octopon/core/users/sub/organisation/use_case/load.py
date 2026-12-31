"""Use case for loading an organisation."""

from jupiter.framework.use_case_io import (
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationReadonlyContext,
    OctoponOrganisationReadonlyUseCase,
)
from octopon.core.users.sub.organisation.root import Organisation
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole


@use_case_args
class LoadOrganisationArgs(OctoponOrganisationArgs):
    """Load organisation args."""


@use_case_result
class LoadOrganisationResult(UseCaseResultBase):
    """Load organisation result."""

    organisation: Organisation
    # That of whoever asks.
    role: OrganisationRole


class LoadOrganisationUseCase(
    OctoponOrganisationReadonlyUseCase[LoadOrganisationArgs, LoadOrganisationResult]
):
    """Load an organisation, and what whoever asks may do there."""

    async def _execute(
        self,
        context: OctoponOrganisationReadonlyContext,
        args: LoadOrganisationArgs,
    ) -> LoadOrganisationResult:
        """Execute the command's action."""
        return LoadOrganisationResult(
            organisation=context.organisation, role=context.membership.role
        )
