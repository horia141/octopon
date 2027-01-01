"""Use case for finding the templates."""

from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.apps.sub.template.template import AppTemplate
from octopon.core.config import (
    OctoponLoggedInReadonlyContext,
    OctoponLoggedInReadonlyUseCase,
)


@use_case_args
class FindAppTemplatesArgs(UseCaseArgsBase):
    """Find app templates args."""


@use_case_result
class FindAppTemplatesResult(UseCaseResultBase):
    """Find app templates result."""

    # By title.
    templates: list[AppTemplate]


class FindAppTemplatesUseCase(
    OctoponLoggedInReadonlyUseCase[FindAppTemplatesArgs, FindAppTemplatesResult]
):
    """Find the templates that an app can be made from."""

    async def _execute(
        self, context: OctoponLoggedInReadonlyContext, args: FindAppTemplatesArgs
    ) -> FindAppTemplatesResult:
        """Execute the command's action."""
        return FindAppTemplatesResult(templates=self._ports.need_app_templates().all)
