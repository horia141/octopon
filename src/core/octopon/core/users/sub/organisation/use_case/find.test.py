"""Tests for finding the organisations that somebody is in."""

from jupiter.framework.base.entity_id import EntityId
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.world import World
from octopon.core.users.sub.organisation.sub.membership.role import OrganisationRole
from octopon.core.users.sub.organisation.use_case.find import (
    FindOrganisationsArgs,
    FindOrganisationsUseCase,
)


async def _find(world: World, as_user: EntityId | None = None) -> list[tuple[str, str]]:
    result = await world.execute(
        FindOrganisationsUseCase, FindOrganisationsArgs(), as_user=as_user
    )
    return [(str(e.organisation.name), e.role.value) for e in result.entries]


async def test_somebody_new_is_in_none(world: World) -> None:
    """Which is fine."""
    assert await _find(world) == []


async def test_users_see_only_the_organisations_that_they_are_in(world: World) -> None:
    """By name, in capitals or not, and with their own role in each."""
    bob = await world.sign_up(EmailAddress("bob@example.com"))
    looms = await world.create_organisation("looms", owner=bob)
    await world.create_organisation("Bridges", owner=bob)
    await world.create_organisation("Analytical Engines")
    await world.create_organisation("Mathematics")
    await world.add_member(looms, world.user_ref_id, OrganisationRole.MEMBER)

    assert await _find(world) == [
        ("Analytical Engines", "owner"),
        ("looms", "member"),
        ("Mathematics", "owner"),
    ]
    assert await _find(world, bob) == [("Bridges", "owner"), ("looms", "owner")]
