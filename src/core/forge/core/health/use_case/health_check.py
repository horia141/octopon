"""Finding out whether ThoughtForge works."""

from forge.core.guest_readonly_use_case import ForgeGuestReadonlyUseCase
from jupiter.framework.use_case import GuestReadonlyContext
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)


@use_case_args
class HealthCheckArgs(UseCaseArgsBase):
    """There is nothing to say."""


@use_case_result
class HealthCheckResult(UseCaseResultBase):
    """What works."""

    database_works: bool


class HealthCheckUseCase(ForgeGuestReadonlyUseCase[HealthCheckArgs, HealthCheckResult]):
    """Find out whether ThoughtForge works, down to its database."""

    async def _execute(
        self, context: GuestReadonlyContext, args: HealthCheckArgs
    ) -> HealthCheckResult:
        """Execute the use case."""
        return HealthCheckResult(
            database_works=await self._ports.database_check.works()
        )
