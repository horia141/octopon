"""Tests for changing an open quick edit."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.builder.sub.quick_edit.service.lock import LockQuickEditService
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


async def test_it_is_as_it_is_once_it_is_ours(world: World) -> None:
    """And not as it was when whoever asks looked."""
    edit = await AppToEdit.make(world)
    before = await edit.entity(await edit.start())
    await edit.work(before.ref_id, a_txt="a")

    async with world.uow() as uow:
        quick_edit, run = await LockQuickEditService().do_at_rest(uow, before)

    assert quick_edit.has_changes
    assert run.ref_id == before.run_ref_id


async def test_some_things_have_to_wait_for_the_agent(world: World) -> None:
    """Others only need it to be open."""
    edit = await AppToEdit.make(world)
    quick_edit = await edit.entity(await edit.start())
    service = LockQuickEditService()

    async with world.uow() as uow:
        await service.do_open(uow, quick_edit)
        with pytest.raises(InputValidationError, match="Stop it first"):
            await service.do_at_rest(uow, quick_edit)

    await edit.work(quick_edit.ref_id)
    await edit.discard(quick_edit.ref_id)
    async with world.uow() as uow:
        with pytest.raises(InputValidationError, match="is over"):
            await service.do_open(uow, quick_edit)
