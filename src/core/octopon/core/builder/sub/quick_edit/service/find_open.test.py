"""Tests for finding the open quick edit of an app."""

from octopon.core.builder.sub.quick_edit.service.find_open import (
    FindOpenQuickEditService,
)
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


async def test_only_the_open_one_is_found(world: World) -> None:
    """There is none once it is over, and never that of another app."""
    edit = await AppToEdit.make(world)
    other = await world.create_app(edit.organisation, "Shop")
    service = FindOpenQuickEditService()
    ref_id = await edit.start()

    async with world.uow() as uow:
        found = await service.do_it(uow, edit.app)
        assert found is not None
        assert found.ref_id == ref_id
        assert await service.do_it(uow, other) is None

    await edit.work(ref_id)
    await edit.discard(ref_id)
    async with world.uow() as uow:
        assert await service.do_it(uow, edit.app) is None
