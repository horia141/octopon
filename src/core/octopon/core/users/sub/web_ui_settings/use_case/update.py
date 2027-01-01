"""Use case for changing how ThoughtForge looks for whoever asks."""

from jupiter.framework.progress_reporter.reporter import ProgressReporter
from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.update_action import UpdateAction
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from octopon.core.config import (
    OctoponLoggedInMutationContext,
    OctoponTransactionalLoggedInMutationUseCase,
)
from octopon.core.users.sub.web_ui_settings.color_scheme import ColorScheme
from octopon.core.users.sub.web_ui_settings.root import WebUiSettings


@use_case_args
class UpdateWebUiSettingsArgs(UseCaseArgsBase):
    """Update web UI settings args."""

    color_scheme: UpdateAction[ColorScheme]
    use_expanded_rail: UpdateAction[bool]


class UpdateWebUiSettingsUseCase(
    OctoponTransactionalLoggedInMutationUseCase[UpdateWebUiSettingsArgs, None]
):
    """Change how ThoughtForge looks for whoever asks."""

    async def _perform_transactional_mutation(
        self,
        uow: DomainUnitOfWork,
        progress_reporter: ProgressReporter,
        context: OctoponLoggedInMutationContext,
        args: UpdateWebUiSettingsArgs,
    ) -> None:
        """Execute the command's action."""
        web_ui_settings = await uow.get_for(WebUiSettings).load_by_parent(
            context.user.ref_id
        )
        await uow.get_for(WebUiSettings).save(
            web_ui_settings.update(
                context.domain_context,
                color_scheme=args.color_scheme,
                use_expanded_rail=args.use_expanded_rail,
            )
        )
