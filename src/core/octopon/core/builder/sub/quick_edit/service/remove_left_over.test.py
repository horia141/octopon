"""Tests for deleting what is left of quick edits."""

import pytest
from jupiter.framework.run.run import Run, RunNotFoundError
from jupiter.framework.run.service.remove import RemoveRunService
from octopon.core.apps.public import App
from octopon.core.builder.sub.quick_edit.root import QuickEdit
from octopon.core.builder.sub.quick_edit.service.remove_left_over import (
    RemoveLeftOverQuickEditsService,
)
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


async def _gone(world: World) -> QuickEdit:
    """A quick edit of an app that somebody deleted."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    await edit.work(ref_id, a_txt="a")
    await edit.discard(ref_id)
    async with world.uow() as uow:
        await uow.get_for(App).remove(world.domain_context(), edit.app)
    return await edit.entity(ref_id)


async def test_those_of_apps_that_are_gone_go(world: World) -> None:
    """With all that was said in them. Those of other apps stay."""
    gone = await _gone(world)
    edit = await AppToEdit.make(world)
    kept = await edit.start()
    await edit.work(kept, a_txt="a")
    service = RemoveLeftOverQuickEditsService(world.ports)

    assert await service.do_it(world.domain_context()) == 1

    async with world.uow() as uow:
        assert [
            it.ref_id for it in await uow.get_for(QuickEdit).find_all_generic()
        ] == [kept]
        with pytest.raises(RunNotFoundError):
            await uow.get_for(Run).load_by_id(gone.run_ref_id)
    assert await edit.changed(kept) == ["a.txt"]
    assert await service.do_it(world.domain_context()) == 0


async def test_files_of_those_that_are_over_go(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """If they could not be deleted right away."""

    async def fail(*_: object) -> None:
        raise OSError("The disk is gone")

    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    await edit.work(ref_id, a_txt="a")
    with monkeypatch.context() as patched:
        patched.setattr(world.ports.need_app_source(), "remove_branch", fail)
        patched.setattr(world.ports.need_object_store(), "remove_all", fail)
        await edit.discard(ref_id)
    assert await edit.is_remembered(ref_id)
    source, key = world.ports.need_app_source(), (await edit.app_entity()).source_key
    assert len(await source.find_branches(key)) == 1

    await RemoveLeftOverQuickEditsService(world.ports).do_it(world.domain_context())

    assert await source.find_branches(key) == []
    assert not await edit.is_remembered(ref_id)


async def test_one_that_fails_does_not_keep_the_others(
    world: World, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """The log says which one."""
    first, second = await _gone(world), await _gone(world)
    app = await world.create_app(await world.create_organisation())
    remove = RemoveRunService.do_it

    async def fail_for_one(self, ctx, run_ref_id):  # type: ignore[no-untyped-def]
        if run_ref_id == first.run_ref_id:
            raise OSError("The disk is gone")
        await remove(self, ctx, run_ref_id)

    async def fail(*_: object) -> None:
        raise OSError("The disk is gone")

    monkeypatch.setattr(RemoveRunService, "do_it", fail_for_one)
    monkeypatch.setattr(world.ports.need_app_source(), "tidy", fail)

    service = RemoveLeftOverQuickEditsService(world.ports)
    assert await service.do_it(world.domain_context()) == 1

    async with world.uow() as uow:
        left = await uow.get_for(QuickEdit).find_all_generic()
    assert [it.ref_id for it in left] == [first.ref_id] != [second.ref_id]
    assert f"Could not delete the quick edit {first.ref_id}" in caplog.text
    assert f"Could not tidy the source of the app {app}" in caplog.text


async def test_an_app_that_is_not_ready_has_nothing_to_tidy(
    world: World, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Its source is not there yet."""

    async def fail(*_args: object, **_kwargs: object) -> None:
        raise OSError("The disk is gone")

    with monkeypatch.context() as patched:
        patched.setattr(world.ports.need_app_source(), "create", fail)
        await world.create_app(await world.create_organisation())
    caplog.clear()

    await RemoveLeftOverQuickEditsService(world.ports).do_it(world.domain_context())

    assert caplog.text == ""
