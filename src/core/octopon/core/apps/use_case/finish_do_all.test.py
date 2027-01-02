"""Tests for making the source of every app where that failed."""

import logging

import pytest
from octopon.core.apps.root import App
from octopon.core.apps.service.finish import FinishAppService
from octopon.core.apps.status import AppStatus
from octopon.core.apps.sub.source.impl.git import GitAppSource
from octopon.core.apps.use_case.finish_do_all import (
    FinishAppsDoAllArgs,
    FinishAppsDoAllUseCase,
)
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World


async def _statuses(world: World) -> dict[str, AppStatus]:
    async with world.uow() as uow:
        apps = await uow.get_for(App).find_all_generic(allow_archived=True)
    return {str(app.name): app.status for app in apps}


async def test_every_app_is_ready_after_it_but_one_that_fails(
    world: World, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Also archived ones. The log says which one failed, and that one is next time."""

    async def fail(*_args: object, **_kwargs: object) -> None:
        raise Exception("the disk is full")

    await world.create_app(await world.create_organisation(), "Ready")
    with monkeypatch.context() as patched:
        patched.setattr(GitAppSource, "create", fail)
        organisation = await world.create_organisation("Another")
        broken = await world.create_app(organisation, "Broken")
        await world.create_app(organisation, "Shop")
        await world.create_app(organisation, "Old", archived=True)
    do_it = FinishAppService.do_it

    async def fail_for_one(self, ctx, app):  # type: ignore[no-untyped-def]
        if app.ref_id == broken:
            raise Exception("a bug")
        return await do_it(self, ctx, app)

    caplog.clear()
    with monkeypatch.context() as patched, caplog.at_level(logging.INFO):
        patched.setattr(FinishAppService, "do_it", fail_for_one)
        await world.execute(FinishAppsDoAllUseCase, FinishAppsDoAllArgs())

    assert await _statuses(world) == {
        "Ready": AppStatus.READY,
        "Broken": AppStatus.CREATING,
        "Shop": AppStatus.READY,
        "Old": AppStatus.READY,
    }
    assert "Finishing 3 apps" in caplog.text
    assert f"Could not make the source of the app {broken}" in caplog.text
    assert "Finished 2 apps" in caplog.text

    await world.execute(FinishAppsDoAllUseCase, FinishAppsDoAllArgs())
    assert set((await _statuses(world)).values()) == {AppStatus.READY}


async def test_quick_edits_that_were_accepted_get_into_their_apps(
    world: World, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """If that failed when somebody accepted them."""

    async def fail(*_args: object, **_kwargs: object) -> None:
        raise Exception("the disk is full")

    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    await edit.work(ref_id, a_txt="a")
    with monkeypatch.context() as patched:
        patched.setattr(GitAppSource, "accept", fail)
        await edit.accept(ref_id)

    with caplog.at_level(logging.INFO):
        await world.execute(FinishAppsDoAllUseCase, FinishAppsDoAllArgs())

    assert (await edit.load(ref_id)).change_id is not None
    assert "Put 1 accepted quick edits in their apps" in caplog.text
