"""Tests for telling the agent of a quick edit something."""

import pytest
from jupiter.framework.errors import InputValidationError
from jupiter.framework.run.command import RunCommand
from jupiter.framework.run.command_kind import RunCommandKind
from octopon.core.builder.sub.quick_edit.service.tell import TellQuickEditService
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


async def test_it_is_saved_and_sent(world: World) -> None:
    """The worker hears of it at once."""
    edit = await AppToEdit.make(world)
    quick_edit = await edit.entity(await edit.start())
    await edit.begin_work(quick_edit.ref_id)
    run_bus = world.ports.need_run_bus()

    await TellQuickEditService(world.ports).do_it(
        world.domain_context(), world.user_ref_id, quick_edit, RunCommandKind.SAY, "Hi"
    )

    async with world.uow() as uow:
        commands = await uow.get_for(RunCommand).find_all(quick_edit.run_ref_id)
    assert {it.text for it in commands} == {"", "Hi"}
    assert len(await run_bus.told_worker(quick_edit.run_ref_id, None, 0)) == 1


async def test_nobody_hears_of_it_once_it_is_over(world: World) -> None:
    """It says so."""
    edit = await AppToEdit.make(world)
    quick_edit = await edit.entity(await edit.start())
    await edit.work(quick_edit.ref_id)
    await edit.discard(quick_edit.ref_id)

    with pytest.raises(InputValidationError, match="is over"):
        await TellQuickEditService(world.ports).do_it(
            *(world.domain_context(), world.user_ref_id, quick_edit),
            *(RunCommandKind.SAY, "Hi"),
        )
