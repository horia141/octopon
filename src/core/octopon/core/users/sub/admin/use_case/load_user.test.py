"""Tests for looking at a user of the instance."""

import pytest
from octopon.core.testing.world import World
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.root import UserNotFoundError
from octopon.core.users.sub.admin.use_case.load_user import (
    AdminLoadUserArgs,
    AdminLoadUserUseCase,
)
from octopon.core.users.sub.admin.user_summary import AdminUserSummary
from octopon.core.users.use_case.close_account import (
    CloseAccountArgs,
    CloseAccountUseCase,
)


async def test_a_user_is_there_until_they_close_their_account(world: World) -> None:
    """With the number of organisations that they are in."""
    await world.create_organisation()
    admin = await world.admin()
    args = AdminLoadUserArgs(ref_id=world.user_ref_id)

    result = await world.execute(AdminLoadUserUseCase, args, as_user=admin.ref_id)

    assert result.user == AdminUserSummary.from_user(await world.user(), 1)
    assert result.auth_methods == [UserAuthMethod.LOCAL]
    await world.execute(CloseAccountUseCase, CloseAccountArgs())
    with pytest.raises(UserNotFoundError):
        await world.execute(AdminLoadUserUseCase, args, as_user=admin.ref_id)
