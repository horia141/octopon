"""Tests for finding the templates."""

from octopon.core.apps.sub.template.use_case.find import (
    FindAppTemplatesArgs,
    FindAppTemplatesUseCase,
)
from octopon.core.testing.world import World


async def test_everybody_gets_all_of_them(world: World) -> None:
    """Also who is in no organisation yet."""
    result = await world.execute(
        FindAppTemplatesUseCase,
        FindAppTemplatesArgs(),
        as_user=(await world.grace()).ref_id,
    )

    assert result.templates == world.ports.need_app_templates().all
    assert "empty" in [str(it.name) for it in result.templates]
