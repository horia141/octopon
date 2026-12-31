"""Tests for finding out what every page starts from."""

from jupiter.framework.base.entity_id import EntityId
from octopon.core.testing.world import AS_GUEST, AsGuest, World
from octopon.core.users.root import User
from octopon.core.users.use_case.load_top_level_info import (
    LoadTopLevelInfoArgs,
    LoadTopLevelInfoUseCase,
)


async def _who(world: World, as_user: EntityId | AsGuest | None = None) -> User | None:
    result = await world.execute(
        LoadTopLevelInfoUseCase, LoadTopLevelInfoArgs(), as_user=as_user
    )
    return result.user


async def test_whoever_is_signed_in_gets_themselves(world: World) -> None:
    """And a guest gets nobody."""
    assert await _who(world) == await world.user()
    assert await _who(world, AS_GUEST) is None


async def test_who_no_longer_has_an_account_is_a_guest(world: World) -> None:
    """Whatever the token that they still have says."""
    assert await _who(world, EntityId("77")) is None
