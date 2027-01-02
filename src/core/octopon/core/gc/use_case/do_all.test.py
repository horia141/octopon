"""Tests for deleting what nobody needs any more."""

import logging

import pytest
from octopon.core.apps.public import App, RemoveLeftOverSourcesService
from octopon.core.apps.sub.source.key import AppSourceKey
from octopon.core.gc.use_case.do_all import GCDoAllArgs, GCDoAllUseCase
from octopon.core.testing.app_to_edit import AppToEdit
from octopon.core.testing.world import World
from octopon.core.users.public import RemoveUnseenDevicesService
from octopon.core.users.sub.device.testing.builders import devices_of, register


async def test_devices_that_nobody_uses_go(world: World) -> None:
    """Those of every user."""
    grace = (await world.grace()).ref_id
    await register(world)
    await register(world, as_user=grace)
    world.time.advance(days=91)
    in_use = await register(world)

    await world.execute(GCDoAllUseCase, GCDoAllArgs())

    assert await devices_of(world) == [in_use]
    assert await devices_of(world, as_user=grace) == []


async def test_one_user_that_fails_does_not_keep_the_others(
    world: World, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """It says whose it was."""
    grace = (await world.grace()).ref_id
    await register(world)
    await register(world, as_user=grace)
    world.time.advance(days=91)
    remove = RemoveUnseenDevicesService.do_it

    async def fail_for_grace(self, ctx, uow, user):  # type: ignore[no-untyped-def]
        if user.ref_id == grace:
            raise Exception("a bug")
        return await remove(self, ctx, uow, user)

    monkeypatch.setattr(RemoveUnseenDevicesService, "do_it", fail_for_grace)

    with caplog.at_level(logging.INFO):
        await world.execute(GCDoAllUseCase, GCDoAllArgs())

    assert await devices_of(world) == []
    assert len(await devices_of(world, as_user=grace)) == 1
    assert f"Could not clean up after the user {grace}" in caplog.text
    assert "Deleted 1 devices" in caplog.text


async def _leave_one_over(world: World) -> AppSourceKey:
    """The source of an app that is gone. Gives its key."""
    key = AppSourceKey.new_key()
    await world.ports.need_app_source().create(
        key, [], message="Start", created_at=world.time.get_current_time()
    )
    return key


async def test_sources_that_no_app_has_go(
    world: World, caplog: pytest.LogCaptureFixture
) -> None:
    """And those of apps stay."""
    await world.create_app(await world.create_organisation())
    (kept,) = await world.ports.need_app_source().find_all()
    await _leave_one_over(world)

    with caplog.at_level(logging.INFO):
        await world.execute(GCDoAllUseCase, GCDoAllArgs())

    assert await world.ports.need_app_source().find_all() == [kept]
    assert "Deleted 1 sources" in caplog.text


async def test_sources_that_stay_do_not_keep_the_rest(
    world: World, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """It says why they did."""
    await register(world)
    world.time.advance(days=91)

    async def fail(_self: RemoveLeftOverSourcesService) -> int:
        raise Exception("the disk is gone")

    monkeypatch.setattr(RemoveLeftOverSourcesService, "do_it", fail)
    await world.execute(GCDoAllUseCase, GCDoAllArgs())

    assert await devices_of(world) == []
    assert "Could not clean up after the apps that are gone" in caplog.text
    assert "the disk is gone" in caplog.text


async def test_what_is_left_of_quick_edits_goes(
    world: World, caplog: pytest.LogCaptureFixture
) -> None:
    """Here, of one whose app was deleted."""
    edit = await AppToEdit.make(world)
    ref_id = await edit.start()
    await edit.work(ref_id)
    await edit.discard(ref_id)
    async with world.uow() as uow:
        await uow.get_for(App).remove(world.domain_context(), edit.app)

    with caplog.at_level(logging.INFO):
        await world.execute(GCDoAllUseCase, GCDoAllArgs())

    assert "Deleted 1 quick edits" in caplog.text
