"""Keeps the source of apps in git repositories on disk."""

import asyncio
import re
import shutil
import tempfile
import uuid
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Final

from jupiter.framework.base.timestamp import Timestamp
from octopon.core.apps.sub.source.app_source import (
    AppSource,
    SourceMovedError,
    SourceNotFoundError,
)
from octopon.core.apps.sub.source.branch import SourceBranch
from octopon.core.apps.sub.source.bundle import WORK_REF, SourceBundle
from octopon.core.apps.sub.source.change import SourceChange
from octopon.core.apps.sub.source.change_id import SourceChangeId
from octopon.core.apps.sub.source.content import SourceContent
from octopon.core.apps.sub.source.diff import SourceDiff
from octopon.core.apps.sub.source.entry import SourceEntry
from octopon.core.apps.sub.source.file import MAX_TEXT_SIZE, SourceFile
from octopon.core.apps.sub.source.file_change import SourceFileChange
from octopon.core.apps.sub.source.file_diff import SourceFileDiff
from octopon.core.apps.sub.source.key import AppSourceKey
from octopon.core.apps.sub.source.new_file import NewSourceFile
from octopon.core.apps.sub.source.path import SourcePath
from octopon.core.apps.sub.source.run_git import run_git

# The first one that can be told to leave the settings of a user alone.
_MIN_VERSION: Final[tuple[int, int]] = (2, 32)
_BRANCH: Final[str] = "main"
# In full, or a tag of that name would win.
_REF: Final[str] = f"refs/heads/{_BRANCH}"
# In bytes, for all the files of a change together. The rest is too long.
_MAX_DIFF_SIZE: Final[int] = 4 * MAX_TEXT_SIZE

# A repository, or one that was never finished.
_OURS: Final[re.Pattern[str]] = re.compile(r"([0-9a-f-]{36})\.(git|new-[0-9a-f]+)")

_FILE_CHANGES: Final[dict[str, SourceFileChange]] = {
    "A": SourceFileChange.ADDED,
    "D": SourceFileChange.REMOVED,
    "R": SourceFileChange.MOVED,
}


def _ref(branch: SourceBranch) -> str:
    """The full name of a branch."""
    return f"refs/heads/{branch}"


def _plain(author: str) -> str:
    """A name without what means something in a commit, as git leaves that out too."""
    return " ".join(re.sub(r"[<>\0]", "", author).split()) or "Somebody"


class GitAppSource(AppSource):
    """Keeps the source of each app in a bare git repository, in a folder of this machine.

    What is being made has a name of its own next to it, as in `<key>.new-<random>`, until
    it is finished.
    """

    _folder: Final[Path]
    _author: Final[str]

    def __init__(self, folder: Path, *, author: str) -> None:
        """Constructor. The author is who makes the first change of an app."""
        self._folder = folder
        self._author = author

    async def prepare(self) -> None:
        """Make the folder, and check that there is a git that can do what we need."""
        self._folder.mkdir(parents=True, exist_ok=True)
        try:
            said = (await run_git("--version")).decode()
        except FileNotFoundError as err:
            raise Exception("The source of apps is kept with git: install it") from err
        version = re.search(r"(\d+)\.(\d+)", said)
        if version is None or (int(version[1]), int(version[2])) < _MIN_VERSION:
            wanted = ".".join(str(it) for it in _MIN_VERSION)
            raise Exception(
                f"The source of apps needs git {wanted}, and this is {said.strip()}"
            )

    async def create(
        self,
        key: AppSourceKey,
        files: Sequence[NewSourceFile],
        *,
        message: str,
        created_at: Timestamp,
    ) -> None:
        """Make the repository of an app, with one commit."""
        repository = self._repository(key)
        if not repository.exists():
            unfinished = self._folder / f"{key}.new-{uuid.uuid4().hex}"
            try:
                await run_git(
                    *("init", "--quiet", "--bare", "--template="),
                    *(f"--initial-branch={_BRANCH}", str(unfinished)),
                )
                await run_git(
                    *(f"--git-dir={unfinished}", "fast-import", "--quiet", "--done"),
                    stdin=self._first_commit(files, message, created_at),
                )
                unfinished.rename(repository)
            except Exception:
                # Unless somebody else was faster, and maybe cleaned up after us.
                if not repository.exists():
                    raise
        await self._remove_unfinished(key)

    async def exists(self, key: AppSourceKey) -> bool:
        """Whether there is a repository. One that is not finished has another name."""
        return self._repository(key).exists()

    async def remove(self, key: AppSourceKey) -> None:
        """Delete the repository of an app."""
        await self._remove_unfinished(key)
        await asyncio.to_thread(
            shutil.rmtree, self._repository(key), ignore_errors=True
        )

    async def find_all(self) -> list[AppSourceKey]:
        """The keys of all repositories in the folder."""
        # Not what else there may be, such as what macOS puts in a folder that somebody looks at.
        ours = [_OURS.fullmatch(entry.name) for entry in self._folder.iterdir()]
        return [AppSourceKey(key) for key in sorted({it[1] for it in ours if it})]

    async def list_folder(
        self, key: AppSourceKey, path: SourcePath
    ) -> list[SourceEntry]:
        """What is in a folder on the main branch."""
        entries = [
            SourceEntry(
                path=entry_path,
                is_folder=kind == "tree",
                size=None if kind == "tree" else int(size),
            )
            for kind, _, size, entry_path in await self._tree(
                key, None if path.is_top else f"{path}/"
            )
            # The other kind is somebody else's repository, which is not in here.
            if kind in ("tree", "blob")
        ]
        # There are no empty folders in git.
        if not entries and not path.is_top:
            raise SourceNotFoundError(f"There is no folder {path}")
        return sorted(entries, key=lambda it: it.sort_key)

    async def read_file(self, key: AppSourceKey, path: SourcePath) -> SourceFile:
        """A file on the main branch. That of a link is where it goes."""
        found = [] if path.is_top else await self._tree(key, str(path))
        if not found or found[0][0] != "blob":
            raise SourceNotFoundError(f"There is no file {path}")
        [(_, blob, size, _)] = found
        if int(size) > MAX_TEXT_SIZE:
            return SourceFile.too_long(path, int(size))
        return SourceFile.from_bytes(
            path, await self._git(key, "cat-file", "blob", blob)
        )

    async def find_changes(
        self, key: AppSourceKey, *, limit: int
    ) -> list[SourceChange]:
        """The latest commits of the main branch."""
        return await self._log(key, _REF, limit=limit)

    async def load_change(
        self, key: AppSourceKey, change_id: SourceChangeId
    ) -> SourceDiff:
        """A commit, and how it differs from the one before it."""
        found = await self._git(
            *(key, "cat-file", "--batch-check=%(objecttype)"),
            stdin=f"{change_id}^{{commit}}\n".encode(),
        )
        if found != b"commit\n":
            raise SourceNotFoundError(f"There is no change {change_id}")
        [change] = await self._log(key, str(change_id), limit=1)
        files = await self._diff(
            *(key, "--root", "--no-commit-id", "--diff-merges=first-parent"),
            str(change_id),
        )
        return SourceDiff(change=change, files=files)

    async def pack(self, key: AppSourceKey, branch: SourceBranch) -> SourceBundle:
        """A bundle of the main branch, and of this one if it is there."""
        refs = [_REF, *([_ref(branch)] if await self._has(key, branch) else [])]
        return SourceBundle.from_bytes(
            await self._git(key, "bundle", "create", "--quiet", "-", *refs)
        )

    async def take_over(
        self, key: AppSourceKey, branch: SourceBranch, work: SourceBundle
    ) -> bool:
        """Get the one commit that is work from a bundle, and have the branch be that.

        Git does not check what it gets from a bundle. So that first goes into a repository
        of its own, which is thrown away, and ours gets it from there.
        """
        content = SourceBundle.of_work(work.to_bytes()).to_bytes()
        fetch = ("fetch", "--quiet", "--no-tags", "--no-write-fetch-head")
        with tempfile.TemporaryDirectory(prefix="octopon-work-") as name:
            bundle, other = Path(name) / "bundle", Path(name) / "git"
            bundle.write_bytes(content)
            await run_git("init", "--quiet", "--bare", "--template=", str(other))
            # The bundle only has what is new.
            alternates = other / "objects" / "info" / "alternates"
            alternates.parent.mkdir(exist_ok=True)
            alternates.write_text(f"{self._repository(key).absolute() / 'objects'}\n")
            await run_git(
                *(f"--git-dir={other}", *fetch, str(bundle), f"{WORK_REF}:{WORK_REF}")
            )
            await self._git(
                *(key, "-c", "fetch.fsckObjects=true", "-c", "gc.auto=0", *fetch),
                *("--no-recurse-submodules", str(other), f"+{WORK_REF}:{_ref(branch)}"),
            )
        return await self._tree_of(key, _REF) != await self._tree_of(key, _ref(branch))

    async def compare(
        self, key: AppSourceKey, branch: SourceBranch
    ) -> list[SourceFileDiff]:
        """How a branch differs from the main branch."""
        # It can be deleted at any moment, and its commit is there for a while after that.
        commit = await self._git(
            key, "for-each-ref", "--format=%(objectname)", _ref(branch)
        )
        if not commit:
            return []
        return await self._diff(key, _REF, commit.decode().strip())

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
        """Make one commit with all that is on a branch, and have the main branch be that."""
        tree = await self._tree_of(key, _ref(branch))
        [last, *earlier] = await self._log(key, _REF, limit=2)
        if last.id != onto:
            if (
                [it.id for it in earlier] == [onto]
                # It may have been done already, without us getting to know.
                and await self._tree_of(key, _REF) == tree
            ):
                return last.id
            raise SourceMovedError(f"The source {key} is not at {onto} any more")
        by = f"{_plain(author)} <> {int(made_at.value.timestamp())} +0000"
        made = await self._git(
            *(key, "hash-object", "-t", "commit", "-w", "--stdin"),
            stdin=(
                f"tree {tree}\nparent {onto}\nauthor {by}\ncommitter {by}\n\n{message}\n"
            ).encode(),
        )
        change_id = SourceChangeId(made.decode().strip())
        # Only if nobody else was faster.
        await self._git(key, "update-ref", _REF, str(change_id), str(onto))
        return change_id

    async def remove_branch(self, key: AppSourceKey, branch: SourceBranch) -> None:
        """Delete a branch, if it is there."""
        await self._git(key, "update-ref", "-d", _ref(branch))

    async def find_branches(self, key: AppSourceKey) -> list[SourceBranch]:
        """All of ours, which the main branch is not."""
        found = await self._git(
            key, "for-each-ref", "--format=%(refname:strip=2)", "refs/heads/"
        )
        return [
            SourceBranch(name) for name in found.decode().split() if name != _BRANCH
        ]

    async def tidy(self, key: AppSourceKey) -> None:
        """Delete the objects that no branch has."""
        # What was just put in may not be on a branch yet.
        await self._git(key, "gc", "--quiet", "--prune=1.hour.ago")

    def _repository(self, key: AppSourceKey) -> Path:
        return self._folder / f"{key}.git"

    async def _remove_unfinished(self, key: AppSourceKey) -> None:
        for unfinished in self._folder.glob(f"{key}.new-*"):
            await asyncio.to_thread(shutil.rmtree, unfinished, ignore_errors=True)

    def _first_commit(
        self, files: Sequence[NewSourceFile], message: str, created_at: Timestamp
    ) -> bytes:
        """What `git fast-import` makes a commit from."""
        said = message.encode()
        seconds = int(created_at.value.timestamp())
        parts = [
            f"commit {_REF}\n".encode(),
            # Nobody's address, as this is for everybody who gets the source.
            f"committer {self._author} <> {seconds} +0000\n".encode(),
            b"data %d\n%b\n" % (len(said), said),
        ]
        for file in files:
            mode = "100755" if file.is_executable else "100644"
            path = str(file.path)
            for plain, escaped in (("\\", "\\\\"), ('"', '\\"'), ("\n", "\\n")):
                path = path.replace(plain, escaped)
            parts.append(f'M {mode} inline "{path}"\n'.encode())
            parts.append(b"data %d\n%b\n" % (len(file.content), file.content))
        return b"".join((*parts, b"done\n"))

    async def _has(self, key: AppSourceKey, branch: SourceBranch) -> bool:
        """Whether there is a branch."""
        return bool(await self._git(key, "for-each-ref", _ref(branch)))

    async def _tree_of(self, key: AppSourceKey, ref: str) -> str:
        """The id of all the files together."""
        return (
            (await self._git(key, "rev-parse", "--verify", f"{ref}^{{tree}}"))
            .decode()
            .strip()
        )

    async def _diff(self, key: AppSourceKey, *what: str) -> list[SourceFileDiff]:
        """How a commit differs from the one before it, or two from each other."""
        diff = (
            *("diff-tree", "-r", "--find-renames", "--no-ext-diff", "--no-textconv"),
            *what[:-1],
        )
        # The names are only safe to read in the first, and the lines are only in the second.
        names = await self._git(key, *diff, "--raw", "-z", what[-1], "--")
        patch = await self._git(
            key, *diff, "--patch", what[-1], "--", at_most=_MAX_DIFF_SIZE
        )
        return list(self._file_diffs(names, patch))

    async def _tree(
        self, key: AppSourceKey, path: str | None
    ) -> list[tuple[str, str, str, SourcePath]]:
        """The kind, id, size and path of what is at a path, or in it if it ends in a slash."""
        listed = await self._git(
            *(key, "ls-tree", "-z", "-l", "--full-tree", _REF),
            *(() if path is None else ("--", path)),
        )
        entries = []
        for line in listed.split(b"\0")[:-1]:
            about, _, name = line.partition(b"\t")
            _, kind, id_, size = about.decode().split()
            entries.append((kind, id_, size, SourcePath(name.decode(errors="replace"))))
        return entries

    async def _log(
        self, key: AppSourceKey, start: str, *, limit: int
    ) -> list[SourceChange]:
        logged = await self._git(
            *(key, "log", "-z", "--format=%H%n%an%n%ct%n%s%n%b"),
            *(f"--max-count={limit}", start, "--"),
        )
        changes = []
        for commit in logged.decode(errors="replace").split("\0")[:-1]:
            id_, author, seconds, title, text = commit.split("\n", 4)
            changes.append(
                SourceChange(
                    id=SourceChangeId(id_),
                    author=author,
                    made_at=Timestamp.from_unix_timestamp(int(seconds)),
                    title=title,
                    text=text.strip(),
                )
            )
        return changes

    @staticmethod
    def _file_diffs(names: bytes, patch: bytes) -> Iterator[SourceFileDiff]:
        """Put together what git says of the same files in two ways, in the same order."""
        # A line of a file never starts like this, as it has a `+`, `-` or space before it.
        patches = (b"\n" + patch).split(b"\ndiff --git ")[1:]
        if len(patch) > _MAX_DIFF_SIZE:
            patches.pop()
        words = iter(names.split(b"\0")[:-1])
        for about in words:
            letter = about.decode().split()[-1][0]
            path = old_path = next(words)
            if letter == "R":
                path = next(words)
            # If a file became a link, or the other way around, it is removed and added.
            count = 2 if letter == "T" else 1
            content = SourceContent.TEXT
            lines = []
            for one in patches[:count]:
                head, found, rest = one.removesuffix(b"\n").partition(b"\n@@ ")
                if found:
                    lines.append("@@ " + rest.decode(errors="replace"))
                elif b"\nBinary files " in head:
                    content = SourceContent.NOT_TEXT
            text = "\n".join(lines)
            if len(patches) < count or len(text) > MAX_TEXT_SIZE:
                content = SourceContent.TOO_LONG
            del patches[:count]
            yield SourceFileDiff(
                path=SourcePath(path.decode(errors="replace")),
                old_path=(
                    SourcePath(old_path.decode(errors="replace"))
                    if letter == "R"
                    else None
                ),
                change=_FILE_CHANGES.get(letter, SourceFileChange.CHANGED),
                content=content,
                lines=text if content == SourceContent.TEXT else "",
            )

    async def _git(
        self,
        key: AppSourceKey,
        *args: str,
        stdin: bytes | None = None,
        at_most: int | None = None,
    ) -> bytes:
        """Run git on the repository of an app."""
        repository = self._repository(key)
        if not repository.is_dir():
            raise SourceNotFoundError(f"There is no source {key}")
        return await run_git(
            # A path is only a path, and no pattern.
            *(f"--git-dir={repository}", "--literal-pathspecs", *args),
            stdin=stdin,
            at_most=at_most,
        )
