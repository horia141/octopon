"""What keeps files that are saved as a whole."""

import abc


class ObjectNotFoundError(Exception):
    """Error raised when there is no file with a key."""


class ObjectStore(abc.ABC):
    """What keeps files that are saved as a whole.

    Each has a key, which is names with a slash between them, such as `runs/1/events/1-1.jsonl`.
    """

    @abc.abstractmethod
    async def save(self, key: str, content: bytes) -> None:
        """Save a file, in place of the one with this key if there is one.

        Once this is done it is there for good, and before that nobody sees any of it.
        """

    @abc.abstractmethod
    async def load(self, key: str) -> bytes:
        """What is in a file."""

    @abc.abstractmethod
    async def remove_all(self, folder: str) -> None:
        """Delete all files whose keys start with these names, if there are any."""
