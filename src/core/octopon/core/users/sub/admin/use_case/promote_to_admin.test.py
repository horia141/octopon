"""Tests for making another user an admin."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.testing.world import World
from octopon.core.users.role import UserRole
from octopon.core.users.sub.admin.use_case.promote_to_admin import (
    PromoteToAdminArgs,
    PromoteToAdminUseCase,
)


async def test_an_admin_makes_somebody_else_one(world: World) -> None:
    """Once, and who does it stays one too."""
    admin = await world.admin()
    args = PromoteToAdminArgs(ref_id=world.user_ref_id)

    await world.execute(PromoteToAdminUseCase, args, as_user=admin.ref_id)

    assert (await world.user()).role == UserRole.ADMIN
    # So Ada can do it as well now.
    with pytest.raises(InputValidationError, match="Grace is an admin already"):
        await world.execute(
            PromoteToAdminUseCase, PromoteToAdminArgs(ref_id=admin.ref_id)
        )
