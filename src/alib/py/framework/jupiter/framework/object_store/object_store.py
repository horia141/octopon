"""What keeps files that are saved once and never change."""

import abc


class ObjectNotFoundError(Exception):
    """Error raised when there is no file with a key."""


class ObjectStore(abc.ABC):
    """What keeps files that are saved once and never change.

    Each has a key, which is names with a slash between them, such as `runs/1/events/1-1.jsonl`.
    """

    @abc.abstractmethod
    async def save(self, key: str, content: bytes) -> None:
        """Save a file. Once this is done it is there for good, and before that not at all."""

    @abc.abstractmethod
    async def load(self, key: str) -> bytes:
        """What is in a file."""

    @abc.abstractmethod
    async def remove_all(self, folder: str) -> None:
        """Delete all files whose keys start with these names, if there are any."""
