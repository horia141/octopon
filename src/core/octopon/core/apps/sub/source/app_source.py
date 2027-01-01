"""What keeps the source of apps."""

from abc import ABC, abstractmethod
from collections.abc import Sequence

from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.storage.repository import EntityNotFoundError
from octopon.core.apps.sub.source.change import SourceChange
from octopon.core.apps.sub.source.change_id import SourceChangeId
from octopon.core.apps.sub.source.diff import SourceDiff
from octopon.core.apps.sub.source.entry import SourceEntry
from octopon.core.apps.sub.source.file import SourceFile
from octopon.core.apps.sub.source.key import AppSourceKey
from octopon.core.apps.sub.source.new_file import NewSourceFile
from octopon.core.apps.sub.source.path import SourcePath


class SourceNotFoundError(EntityNotFoundError):
    """Raised when there is no such source, or no such thing in it."""


class AppSource(ABC):
    """Keeps the source of apps, each under a key that only its app knows.

    It does not ask who may see what. That is up to the use cases.
    """

    @abstractmethod
    async def create(
        self,
        key: AppSourceKey,
        files: Sequence[NewSourceFile],
        *,
        message: str,
        created_at: Timestamp,
    ) -> None:
        """Make the source of an app, with these files as its first change.

        It is made completely or not at all. If it is there already, nothing changes.
        """

    @abstractmethod
    async def exists(self, key: AppSourceKey) -> bool:
        """Whether the source of an app is there, which it is only once it is complete."""

    @abstractmethod
    async def remove(self, key: AppSourceKey) -> None:
        """Delete the source of an app, and what is left of it if it was never finished."""

    @abstractmethod
    async def find_all(self) -> list[AppSourceKey]:
        """The keys of everything that is kept here, also of what was never finished."""

    @abstractmethod
    async def list_folder(
        self, key: AppSourceKey, path: SourcePath
    ) -> list[SourceEntry]:
        """What is in a folder as it is now: folders first, and then files."""

    @abstractmethod
    async def read_file(self, key: AppSourceKey, path: SourcePath) -> SourceFile:
        """A file as it is now."""

    @abstractmethod
    async def find_changes(
        self, key: AppSourceKey, *, limit: int
    ) -> list[SourceChange]:
        """The latest changes, with the newest first."""

    @abstractmethod
    async def load_change(
        self, key: AppSourceKey, change_id: SourceChangeId
    ) -> SourceDiff:
        """A change, with what it did to each file."""
