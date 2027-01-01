"""Use case for creating an app."""

from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case_io import (
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.apps.description import AppDescription
from octopon.core.apps.name import AppName
from octopon.core.apps.root import App
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponTransactionalOrganisationMutationUseCase,
)


@use_case_args
class CreateAppArgs(OctoponOrganisationArgs):
    """Create app args."""

    name: AppName
    description: AppDescription | None


@use_case_result
class CreateAppResult(UseCaseResultBase):
    """Create app result."""

    new_app: App


class CreateAppUseCase(
    OctoponTransactionalOrganisationMutationUseCase[CreateAppArgs, CreateAppResult]
):
    """Create an app, which all the members of the organisation can then work on."""

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: CreateAppArgs,
    ) -> CreateAppResult:
        """Execute the command's action."""
        new_app = await uow.get_for(App).create(
            App.new_app(
                context.domain_context,
                organisation_ref_id=context.organisation.ref_id,
                name=args.name,
                description=args.description,
            )
        )
        await progress_reporter.mark_created(new_app)
        return CreateAppResult(new_app=new_app)
