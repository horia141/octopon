"""Use case for changing the properties of an organisation."""

from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.update_action import UpdateAction
from jupiter.framework.use_case import mutation_use_case
from jupiter.framework.use_case_io import use_case_args
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponTransactionalOrganisationMutationUseCase,
)
from octopon.core.users.sub.organisation.name import OrganisationName
from octopon.core.users.sub.organisation.root import (
    Organisation,
    OrganisationRepository,
)
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole


@use_case_args
class UpdateOrganisationArgs(OctoponOrganisationArgs):
    """Update organisation args."""

    name: UpdateAction[OrganisationName]


@mutation_use_case(OrganisationRole.OWNER)
class UpdateOrganisationUseCase(
    OctoponTransactionalOrganisationMutationUseCase[UpdateOrganisationArgs, None]
):
    """Change the properties of an organisation."""

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: UpdateOrganisationArgs,
    ) -> None:
        """Execute the command's action."""
        ref_id = context.organisation.ref_id
        # What is saved is all of the organisation. So it is loaded again once nobody
        # else can change it, such as by closing it with the account of its last member.
        await uow.get(OrganisationRepository).lock(ref_id)
        organisation = await uow.get_for(Organisation).load_by_id(ref_id)
        await uow.get_for(Organisation).save(
            organisation.update(context.domain_context, name=args.name)
        )
