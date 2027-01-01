"""Use case for finding out how ThoughtForge looks for whoever asks."""

from jupiter.framework.storage.repository import DomainUnitOfWork
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.config import (
    OctoponLoggedInReadonlyContext,
    OctoponTransactionalLoggedInReadOnlyUseCase,
)
from octopon.core.users.sub.web_ui_settings.root import WebUiSettings


@use_case_args
class LoadWebUiSettingsArgs(UseCaseArgsBase):
    """Load web UI settings args."""


@use_case_result
class LoadWebUiSettingsResult(UseCaseResultBase):
    """Load web UI settings result."""

    web_ui_settings: WebUiSettings


class LoadWebUiSettingsUseCase(
    OctoponTransactionalLoggedInReadOnlyUseCase[
        LoadWebUiSettingsArgs, LoadWebUiSettingsResult
    ]
):
    """Find out how ThoughtForge looks for whoever asks."""

    async def _perform_transactional_read(
        self,
        uow: DomainUnitOfWork,
        context: OctoponLoggedInReadonlyContext,
        args: LoadWebUiSettingsArgs,
    ) -> LoadWebUiSettingsResult:
        """Execute the command's action."""
        return LoadWebUiSettingsResult(
            web_ui_settings=await uow.get_for(WebUiSettings).load_by_parent(
                context.user.ref_id
            )
        )
