"""Tests for finding out whether ThoughtForge works."""

from octopon.core.health.use_case.health_check import (
    HealthCheckArgs,
    HealthCheckResult,
    HealthCheckUseCase,
)
from octopon.core.testing.config import FakeDatabaseCheck
from octopon.core.testing.world import MakeWorld, World


async def test_works_down_to_the_database(world: World) -> None:
    """Anybody can ask."""
    result = await world.execute(HealthCheckUseCase, HealthCheckArgs())
    assert result == HealthCheckResult(database_works=True)


async def test_says_that_the_database_does_not_work(make_world: MakeWorld) -> None:
    """That is an answer, and not an error."""
    async with make_world(database_check=FakeDatabaseCheck(False)) as world:
        result = await world.execute(HealthCheckUseCase, HealthCheckArgs())
    assert result == HealthCheckResult(database_works=False)
