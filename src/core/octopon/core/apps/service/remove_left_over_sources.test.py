"""Tests for deleting the sources that no app has."""

from octopon.core.apps.service.remove_left_over_sources import (
    RemoveLeftOverSourcesService,
)
from octopon.core.apps.sub.source.key import AppSourceKey
from octopon.core.testing.world import World


async def test_only_what_no_app_has_goes(world: World) -> None:
    """An archived app is still one, and so is one in any organisation."""
    source = world.ports.need_app_source()
    await world.create_app(await world.create_organisation())
    await world.create_app(await world.create_organisation("Another"), archived=True)
    kept = await source.find_all()
    for _ in range(2):
        await source.create(
            AppSourceKey.new_key(),
            [],
            message="Start",
            created_at=world.time.get_current_time(),
        )

    assert await RemoveLeftOverSourcesService(world.ports).do_it() == 2

    assert len(kept) == 2
    assert await source.find_all() == kept
    assert await RemoveLeftOverSourcesService(world.ports).do_it() == 0
