"""What tests configure ThoughtForge with."""

from dataclasses import dataclass

from octopon.core.config import OctoponGlobalProperties
from octopon.core.env import Env
from octopon.core.health.database_check import DatabaseCheck
from octopon.core.instance import Instance
from octopon.core.universe import Universe


@dataclass(frozen=True)
class FakeDatabaseCheck(DatabaseCheck):
    """Says what it is told to."""

    does_work: bool

    async def works(self) -> bool:
        """What the test says."""
        return self.does_work


def make_global_properties(env: Env = Env.LOCAL) -> OctoponGlobalProperties:
    """Those of a developer's machine, unless told otherwise."""
    return OctoponGlobalProperties(
        public_name="ThoughtForge",
        description="A tool",
        universe=Universe("dev"),
        env=env,
        instance=Instance("test"),
        version="1.2.3",
    )
