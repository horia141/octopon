"""Tests for finding the users of the instance."""

from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.sub.admin.use_case.find_users import (
    AdminFindUsersArgs,
    AdminFindUsersUseCase,
)
from octopon.core.users.use_case.close_account import (
    CloseAccountArgs,
    CloseAccountUseCase,
)


async def test_lists_everybody_with_an_account_by_name(world: World) -> None:
    """With the number of organisations that they are in."""
    carol = await world.sign_up(EmailAddress("carol@example.com"), name="carol")
    bob = await world.sign_up(EmailAddress("bob@example.com"), name="Bob")
    dan = await world.sign_up(EmailAddress("dan@example.com"), name="Dan")
    await world.add_member(await world.create_organisation(), carol)
    await world.create_organisation("Looms")
    await world.execute(CloseAccountUseCase, CloseAccountArgs(), as_user=dan)
    admin = await world.admin()

    result = await world.execute(
        AdminFindUsersUseCase, AdminFindUsersArgs(), as_user=admin.ref_id
    )

    assert [(it.ref_id, it.organisation_count) for it in result.users] == [
        (world.user_ref_id, 2),
        (bob, 0),
        (carol, 1),
        (admin.ref_id, 0),
    ]
