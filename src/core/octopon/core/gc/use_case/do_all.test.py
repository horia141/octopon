"""Tests for deleting what nobody needs any more."""

import logging

import pytest
from octopon.core.gc.use_case.do_all import GCDoAllArgs, GCDoAllUseCase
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
