"""Use case for creating an app."""

import logging

from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.use_case_io import (
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.apps.description import AppDescription
from octopon.core.apps.name import AppName
from octopon.core.apps.root import App
from octopon.core.apps.service.finish import FinishAppService
from octopon.core.apps.sub.template.name import AppTemplateName
from octopon.core.config import (
    OctoponOrganisationArgs,
    OctoponOrganisationMutationContext,
    OctoponOrganisationMutationUseCase,
)

LOGGER = logging.getLogger(__name__)


@use_case_args
class CreateAppArgs(OctoponOrganisationArgs):
    """Create app args."""

    name: AppName
    description: AppDescription | None
    template: AppTemplateName


@use_case_result
class CreateAppResult(UseCaseResultBase):
    """Create app result."""

    # It is not ready if something went wrong. Then it can be tried again.
    new_app: App


class CreateAppUseCase(
    OctoponOrganisationMutationUseCase[CreateAppArgs, CreateAppResult]
):
    """Create an app, which all the members of the organisation can then work on."""

    async def _perform_mutation(
        self,
        progress_reporter: ProgressReporter,
        context: OctoponOrganisationMutationContext,
        args: CreateAppArgs,
    ) -> CreateAppResult:
        """Execute the command's action."""
        template = self._ports.need_app_templates().load(args.template)
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            new_app = await uow.get_for(App).create(
                App.new_app(
                    context.domain_context,
                    organisation_ref_id=context.organisation.ref_id,
                    name=args.name,
                    description=args.description,
                    template=template.name,
                    template_version=template.version,
                )
            )
        await progress_reporter.mark_created(new_app)

        # Once it is saved for sure. Whatever happens from here on, it is not lost.
        try:
            new_app = await FinishAppService(self._ports).do_it(
                context.domain_context, new_app
            )
        except Exception:
            LOGGER.exception("Could not make the source of the app %s", new_app.ref_id)
        return CreateAppResult(new_app=new_app)
