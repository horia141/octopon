"""Use case for deleting the accounts whose email address was never verified."""

import logging
from datetime import timedelta
from typing import Final

from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.use_case import background_mutation_use_case
from jupiter.framework.use_case_io import UseCaseArgsBase, use_case_args
from jupiter.framework.utils.generic_destroyer import generic_destroyer
from octopon.core.config import (
    OctoponBackgroundMutationContext,
    OctoponBackgroundMutationUseCase,
)
from octopon.core.users.role import UserRole
from octopon.core.users.root import User, UserRepository

LOGGER = logging.getLogger(__name__)

# How long somebody who signs up has to verify their address.
_ABANDONED_USER_MIN_AGE: Final[timedelta] = timedelta(days=7)


@use_case_args
class ClearAbandonedUsersArgs(UseCaseArgsBase):
    """Clear abandoned users args."""


@background_mutation_use_case("0 4 * * *")
class ClearAbandonedUsersUseCase(
    OctoponBackgroundMutationUseCase[ClearAbandonedUsersArgs, None]
):
    """Delete whoever did not verify their address in time, with everything of theirs.

    This is not closing an account. The account is gone, so the address can sign up
    again. That is not so for an account that was closed, which stays as it is. Only
    the log of mutations still has that they signed up, with their name and address.

    An admin cannot be removed, and so not here either.
    """

    async def _execute(
        self,
        context: OctoponBackgroundMutationContext,
        args: ClearAbandonedUsersArgs,
    ) -> None:
        """Execute the command's action."""
        right_now = self._time_provider.get_current_time()

        async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
            users = await uow.get_for(User).find_all()
        abandoned = [user for user in users if self._is_abandoned(user, right_now)]

        LOGGER.info("Clearing %d abandoned sign-ups", len(abandoned))
        cleared = 0
        for user in abandoned:
            # Each on its own, so that one that fails does not keep the others.
            try:
                async with self._ports.domain_storage_engine.get_unit_of_work() as uow:
                    user = await uow.get(UserRepository).load_to_change(user.ref_id)
                    if not self._is_abandoned(user, right_now):
                        # They verified their address since.
                        continue
                    await generic_destroyer(
                        context.domain_context, uow, User, user.ref_id
                    )
            except Exception:
                LOGGER.exception("Could not delete the user %s", user.ref_id)
                continue
            LOGGER.info("Deleted the user %s", user.ref_id)
            cleared += 1
        LOGGER.info("Cleared %d abandoned sign-ups", cleared)

    @staticmethod
    def _is_abandoned(user: User, right_now: Timestamp) -> bool:
        return (
            not user.verified
            and user.role != UserRole.ADMIN
            and right_now.the_ts - user.created_time.the_ts >= _ABANDONED_USER_MIN_AGE
        )
