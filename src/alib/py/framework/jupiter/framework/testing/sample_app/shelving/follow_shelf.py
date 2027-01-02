"""Follow how many books are on a shelf."""

from collections.abc import AsyncGenerator

from jupiter.framework.testing.sample_app_support import (
    SampleLoggedInReadonlyContext,
    SampleLoggedInStreamingUseCase,
)
from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)


@use_case_args
class FollowShelfArgs(UseCaseArgsBase):
    """Follow shelf args."""

    until: int


@use_case_result
class FollowShelfResult(UseCaseResultBase):
    """Follow shelf result."""

    count: int


class FollowShelfUseCase(
    SampleLoggedInStreamingUseCase[FollowShelfArgs, FollowShelfResult]
):
    """Follow how many books are on a shelf, while somebody puts them there."""

    async def _perform_stream(
        self, context: SampleLoggedInReadonlyContext, args: FollowShelfArgs
    ) -> AsyncGenerator[FollowShelfResult, None]:
        self._ports.ledger.note(self.__class__.__name__, context.as_str(), args)
        for count in range(args.until + 1):
            yield FollowShelfResult(count=count)

    def get_place(self, result: FollowShelfResult) -> str | None:
        """How many there were. An empty shelf is where everybody starts."""
        return str(result.count) if result.count else None
