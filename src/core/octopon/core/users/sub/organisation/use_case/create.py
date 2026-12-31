"""Use case for creating an organisation."""

from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponTransactionalLoggedInMutationUseCase,
)
from octopon.core.users.sub.organisation.name import OrganisationName
from octopon.core.users.sub.organisation.root import Organisation
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.sub.membership.root import Membership


@use_case_args
class CreateOrganisationArgs(UseCaseArgsBase):
    """Create organisation args."""

    name: OrganisationName


@use_case_result
class CreateOrganisationResult(UseCaseResultBase):
    """Create organisation result."""

    new_organisation: Organisation


class CreateOrganisationUseCase(
    OctoponTransactionalLoggedInMutationUseCase[
        CreateOrganisationArgs, CreateOrganisationResult
    ]
):
    """Create an organisation, which whoever creates it is then the owner of."""

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: CreateOrganisationArgs,
    ) -> CreateOrganisationResult:
        """Execute the command's action."""
        new_organisation = await uow.get_for(Organisation).create(
            Organisation.new_organisation(context.domain_context, name=args.name)
        )
        await uow.get_for(Membership).create(
            Membership.new_membership(
                context.domain_context,
                organisation_ref_id=new_organisation.ref_id,
                user_ref_id=context.user.ref_id,
                role=OrganisationRole.OWNER,
            )
        )
        return CreateOrganisationResult(new_organisation=new_organisation)
