"""What somebody who works on an app has of its source."""

import tempfile
from pathlib import Path
from typing import Final

from octopon.core.apps.sub.source.branch import SourceBranch
from octopon.core.apps.sub.source.bundle import MAX_WORK_SIZE, WORK_REF, SourceBundle
from octopon.core.apps.sub.source.run_git import run_git

# What the work started from. The branches are for whoever works on it to do as they like.
_START_REF: Final[str] = "refs/start"
# Nobody sees it. What it becomes in the app is by who asked for it.
_AUTHOR: Final[dict[str, str]] = {
    "name": "Agent",
    "email": "agent@localhost",
}


class SourceCheckout:
    """What somebody who works on an app has of its source: a repository of their own.

    All that is done in it goes back at once, whether it was committed or not.
    """

    _folder: Final[Path]

    def __init__(self, folder: Path) -> None:
        """Constructor, for one that is there already."""
        self._folder = folder

    @staticmethod
    async def make(
        folder: Path, source: SourceBundle, branch: SourceBranch
    ) -> "SourceCheckout":
        """Make one in an empty folder, with the files as they are on a branch so far."""
        checkout = SourceCheckout(folder)
        await checkout._git(
            "init", "--quiet", "--template=", f"--initial-branch={branch}"
        )
        for what, value in _AUTHOR.items():
            await checkout._git("config", f"user.{what}", value)
        with tempfile.NamedTemporaryFile(prefix="octopon-app-") as bundle:
            bundle.write(source.to_bytes())
            bundle.flush()
            await checkout._git(
                *("fetch", "--quiet", "--update-head-ok", "--no-write-fetch-head"),
                *(bundle.name, "refs/heads/*:refs/heads/*"),
            )
        await checkout._git("update-ref", _START_REF, "refs/heads/main")
        if not await checkout._git("for-each-ref", f"refs/heads/{branch}"):
            await checkout._git("update-ref", f"refs/heads/{branch}", _START_REF)
        await checkout._git("reset", "--quiet", "--hard")
        return checkout

    async def pack_work(self) -> SourceBundle:
        """All the files as they are now, for whoever keeps the source of the app.

        It leaves alone what is staged and committed in here. That can be in any state, such
        as in the middle of a merge.
        """
        with tempfile.TemporaryDirectory(prefix="octopon-index-") as index:
            env = {"GIT_INDEX_FILE": str(Path(index) / "index")}
            # A file that is ignored stays if the app has it.
            await self._git("read-tree", _START_REF, more_env=env)
            await self._git("add", "--all", more_env=env)
            tree = (await self._git("write-tree", more_env=env)).decode().strip()
        commit = await self._git(
            "commit-tree", "--no-gpg-sign", "-p", _START_REF, "-m", "Work", tree
        )
        await self._git("update-ref", WORK_REF, commit.decode().strip())
        return SourceBundle.of_work(
            await self._git(
                *("bundle", "create", "--quiet", "-", WORK_REF, f"^{_START_REF}"),
                at_most=MAX_WORK_SIZE,
            )
        )

    async def _git(
        self,
        *args: str,
        at_most: int | None = None,
        more_env: dict[str, str] | None = None,
    ) -> bytes:
        """Run git in here."""
        return await run_git(
            "-C", str(self._folder), *args, at_most=at_most, more_env=more_env
        )
