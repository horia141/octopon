"""What tests configure ThoughtForge with."""

from dataclasses import dataclass

from forge.core.config import ForgeGlobalProperties
from forge.core.env import Env
from forge.core.health.database_check import DatabaseCheck
from forge.core.instance import Instance
from forge.core.universe import Universe


@dataclass(frozen=True)
class FakeDatabaseCheck(DatabaseCheck):
    """Says what it is told to."""

    does_work: bool

    async def works(self) -> bool:
        """What the test says."""
        return self.does_work


def make_global_properties(env: Env = Env.LOCAL) -> ForgeGlobalProperties:
    """Those of a developer's machine, unless told otherwise."""
    return ForgeGlobalProperties(
        public_name="ThoughtForge",
        description="A tool",
        universe=Universe("dev"),
        env=env,
        instance=Instance("test"),
        version="1.2.3",
    )
