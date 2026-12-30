"""A database that works, or not, as a test says."""

from dataclasses import dataclass

from forge.core.health.database_check import DatabaseCheck


@dataclass(frozen=True)
class FakeDatabaseCheck(DatabaseCheck):
    """Says what it is told to."""

    does_work: bool

    async def works(self) -> bool:
        """What the test says."""
        return self.does_work
