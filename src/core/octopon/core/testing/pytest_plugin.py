"""The fixtures that every test of ThoughtForge can use.

The pytest config loads it (`-p`), so no test imports it:

* `world`: a `World`, in which Ada has signed up;
* `notifying_world`: one where users can also be reached on their devices;
* `make_world`: opens a `World` that is different in some way, as in
  `async with make_world(database_check=FakeDatabaseCheck(False)) as world`.

They are on `postgres_server`, which the plugin of the framework has.

It imports the core only once a fixture runs. pytest loads it before coverage starts, and what is
imported before that would count as never run.
"""

from __future__ import annotations

import functools
from collections.abc import AsyncIterator
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from jupiter.framework.testing.postgres_server import PostgresServer
    from octopon.core.testing.world import MakeWorld, World


@pytest.fixture()
def make_world(postgres_server: PostgresServer) -> MakeWorld:
    """Open a world, with what `World.open` takes."""
    from octopon.core.testing.world import World

    return functools.partial(World.open, postgres_server)


@pytest.fixture()
async def world(make_world: MakeWorld) -> AsyncIterator[World]:
    """ThoughtForge, in which Ada has signed up."""
    async with make_world() as the_world:
        yield the_world


@pytest.fixture()
async def notifying_world(make_world: MakeWorld) -> AsyncIterator[World]:
    """ThoughtForge, in which Ada has signed up and can be sent notifications."""
    from octopon.core.testing.world import WITH_NOTIFICATIONS

    async with make_world(global_properties=WITH_NOTIFICATIONS) as the_world:
        yield the_world
