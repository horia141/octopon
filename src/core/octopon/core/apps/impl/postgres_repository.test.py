"""Tests for the apps, in Postgres."""

import asyncio

from octopon.core.apps.root import AppRepository
from octopon.core.testing.world import World


async def test_who_locks_an_app_makes_others_wait(world: World) -> None:
    """Until they are done. Another app is not held up."""
    organisation = await world.create_organisation()
    app = await world.create_app(organisation)
    another = await world.create_app(organisation, "Shop")
    happened: list[str] = []

    async def lock_too() -> None:
        async with world.uow() as uow:
            await uow.get(AppRepository).lock(app)
            happened.append("second")

    async with world.uow() as uow:
        await uow.get(AppRepository).lock(app)
        waiting = asyncio.create_task(lock_too())
        async with world.uow() as uow_of_another:
            await uow_of_another.get(AppRepository).lock(another)
        await asyncio.sleep(0.2)
        happened.append("first")
    await waiting

    assert happened == ["first", "second"]
