"""What keeps the source of apps."""

from abc import ABC, abstractmethod
from collections.abc import Sequence

from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.storage.repository import EntityNotFoundError
from octopon.core.apps.sub.source.branch import SourceBranch
from octopon.core.apps.sub.source.bundle import SourceBundle
from octopon.core.apps.sub.source.change import SourceChange
from octopon.core.apps.sub.source.change_id import SourceChangeId
from octopon.core.apps.sub.source.diff import SourceDiff
from octopon.core.apps.sub.source.entry import SourceEntry
from octopon.core.apps.sub.source.file import SourceFile
from octopon.core.apps.sub.source.file_diff import SourceFileDiff
from octopon.core.apps.sub.source.key import AppSourceKey
from octopon.core.apps.sub.source.new_file import NewSourceFile
from octopon.core.apps.sub.source.path import SourcePath


class SourceNotFoundError(EntityNotFoundError):
    """Raised when there is no such source, or no such thing in it."""


class SourceMovedError(Exception):
    """Error raised when an app is not any more what the work on it started from."""


class AppSource(ABC):
    """Keeps the source of apps, each under a key that only its app knows.

    It does not ask who may see what. That is up to the use cases.

    What somebody works on is on a branch. Nothing of that is in the app, its files or its
    changes, before it is accepted.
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

    @abstractmethod
    async def pack(self, key: AppSourceKey, branch: SourceBranch) -> SourceBundle:
        """All that somebody needs to work on an app, with what is on a branch so far."""

    @abstractmethod
    async def take_over(
        self, key: AppSourceKey, branch: SourceBranch, work: SourceBundle
    ) -> bool:
        """Put what was done to an app on a branch, in place of what was there.

        It can be from anybody, so nothing else that is in there gets in. Says whether it is
        different from the app.
        """

    @abstractmethod
    async def compare(
        self, key: AppSourceKey, branch: SourceBranch
    ) -> list[SourceFileDiff]:
        """What is different on a branch. Nothing is if there is no such branch."""

    @abstractmethod
    async def accept(
        self,
        key: AppSourceKey,
        branch: SourceBranch,
        *,
        onto: SourceChangeId,
        author: str,
        message: str,
        made_at: Timestamp,
    ) -> SourceChangeId:
        """Make what is on a branch one new change of the app, after its last one.

        Doing it again changes nothing. The branch stays.
        """

    @abstractmethod
    async def remove_branch(self, key: AppSourceKey, branch: SourceBranch) -> None:
        """Delete a branch, if it is there."""

    @abstractmethod
    async def find_branches(self, key: AppSourceKey) -> list[SourceBranch]:
        """All branches that there are."""

    @abstractmethod
    async def tidy(self, key: AppSourceKey) -> None:
        """Give back the room of what is not in the app or on a branch any more."""
