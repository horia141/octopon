"""Use case for finding out what every page starts from."""

from jupiter.framework.use_case_io import (
    UseCaseArgsBase,
    UseCaseResultBase,
    use_case_args,
    use_case_result,
)
from octopon.core.config import (
    OctoponGuestReadonlyContext,
    OctoponGuestReadonlyUseCase,
)
from octopon.core.users.root import User, UserNotFoundError


@use_case_args
class LoadTopLevelInfoArgs(UseCaseArgsBase):
    """Load top level info args."""


@use_case_result
class LoadTopLevelInfoResult(UseCaseResultBase):
    """Load top level info result."""

    # Nobody if whoever asks is not signed in, or no longer has an account.
    user: User | None


class LoadTopLevelInfoUseCase(
    OctoponGuestReadonlyUseCase[LoadTopLevelInfoArgs, LoadTopLevelInfoResult]
):
    """Find out what every page starts from: who is signed in, if somebody is."""

    async def _execute(
        self,
        context: OctoponGuestReadonlyContext,
        args: LoadTopLevelInfoArgs,
    ) -> LoadTopLevelInfoResult:
        """Execute the command's action."""
        if context.auth_token is None:
            return LoadTopLevelInfoResult(user=None)
        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            try:
                user = await uow.get_for(User).load_by_id(
                    context.auth_token.user_ref_id
                )
            except UserNotFoundError:
                return LoadTopLevelInfoResult(user=None)
        return LoadTopLevelInfoResult(user=user)
