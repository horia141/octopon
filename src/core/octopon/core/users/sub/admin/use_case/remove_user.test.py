"""Tests for removing another user from the instance."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import WITH_GOOGLE_APPLE, MakeWorld, World
from octopon.core.users.root import UserNotFoundError
from octopon.core.users.sub.admin.use_case.remove_user import (
    AdminRemoveUserArgs,
    AdminRemoveUserUseCase,
)
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.use_case.load import (
    LoadOrganisationArgs,
    LoadOrganisationUseCase,
)
from octopon.core.users.testing.apple import apple_user_info


async def _remove(world: World, ref_id: EntityId) -> None:
    await world.execute(
        AdminRemoveUserUseCase,
        AdminRemoveUserArgs(ref_id=ref_id),
        as_user=(await world.admin()).ref_id,
    )


async def test_closes_the_account_also_of_the_only_owner(world: World) -> None:
    """Somebody else in the organisation is its owner then."""
    organisation = await world.create_organisation()
    bob = await world.sign_up(EmailAddress("bob@example.com"))
    await world.add_member(organisation, bob)

    await _remove(world, world.user_ref_id)

    with pytest.raises(UserNotFoundError):
        await world.user()
    result = await world.execute(
        LoadOrganisationUseCase,
        LoadOrganisationArgs(organisation_ref_id=organisation),
        as_user=bob,
    )
    assert result.role == OrganisationRole.OWNER
    with pytest.raises(UserNotFoundError):
        await _remove(world, world.user_ref_id)


async def test_an_admin_is_not_removed(world: World) -> None:
    """Not by themselves either."""
    with pytest.raises(InputValidationError, match="An admin"):
        await _remove(world, (await world.admin()).ref_id)


async def test_what_we_have_from_apple_is_given_back(make_world: MakeWorld) -> None:
    """As if they had closed it themselves. If it stays open, we keep that."""
    async with make_world(bare=True, global_properties=WITH_GOOGLE_APPLE) as world:
        admin = await world.sign_up_with_apple(apple_user_info())
        bob = await world.sign_up_with_apple(
            apple_user_info(
                "apple-2",
                "carol@example.com",
                refresh_token="refresh-2",  # nosec B106
            )
        )

        await world.execute(
            AdminRemoveUserUseCase, AdminRemoveUserArgs(ref_id=bob), as_user=admin
        )
        with pytest.raises(InputValidationError, match="An admin"):
            await world.execute(
                AdminRemoveUserUseCase, AdminRemoveUserArgs(ref_id=admin), as_user=admin
            )

        assert world.apple.revoked == ["refresh-2"]
