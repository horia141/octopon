"""Whether the database works."""

import abc


class DatabaseCheck(abc.ABC):
    """Finds out whether the database works."""

    @abc.abstractmethod
    async def works(self) -> bool:
        """Read something from the database, and say whether that worked."""
