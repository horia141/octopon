"""Tests for what somebody who works on an app has of its source."""

import subprocess
from pathlib import Path

import pytest
from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.sub.source.branch import SourceBranch
from octopon.core.apps.sub.source.checkout import SourceCheckout
from octopon.core.apps.sub.source.impl.git import GitAppSource
from octopon.core.apps.sub.source.key import AppSourceKey
from octopon.core.apps.sub.source.new_file import NewSourceFile
from octopon.core.apps.sub.source.path import SourcePath

_KEY = AppSourceKey.new_key()
_BRANCH = SourceBranch("quick-edit-1")


@pytest.fixture()
async def source(tmp_path: Path) -> GitAppSource:
    """One with an app in it."""
    source = GitAppSource(tmp_path / "apps", author="Us")
    await source.prepare()
    await source.create(
        _KEY,
        [
            NewSourceFile(SourcePath("a.txt"), b"a\n"),
            NewSourceFile(SourcePath(".gitignore"), b"*.log\nkept.txt\n"),
            NewSourceFile(SourcePath("kept.txt"), b"kept\n"),
        ],
        message="Start",
        created_at=Timestamp.from_unix_timestamp(1_700_000_000),
    )
    return source


@pytest.fixture()
async def folder(tmp_path: Path) -> Path:
    """Where somebody works on it."""
    folder = tmp_path / "work"
    folder.mkdir()
    return folder


@pytest.fixture()
async def checkout(source: GitAppSource, folder: Path) -> SourceCheckout:
    """What they have of it."""
    return await SourceCheckout.make(folder, await source.pack(_KEY, _BRANCH), _BRANCH)


def _git(folder: Path, *args: str) -> str:
    """What somebody does there themselves."""
    return subprocess.run(
        ["git", "-C", str(folder), *args],
        stdout=subprocess.PIPE,
        check=True,
        text=True,
    ).stdout.strip()


async def _changed(source: GitAppSource, checkout: SourceCheckout) -> list[str]:
    """What is different after what they did was taken over."""
    await source.take_over(_KEY, _BRANCH, await checkout.pack_work())
    return [str(it.path) for it in await source.compare(_KEY, _BRANCH)]


async def test_it_has_the_app(folder: Path, checkout: SourceCheckout) -> None:
    """On a branch with the name of what it is for, and nothing is different yet."""
    assert (folder / "a.txt").read_text() == "a\n"
    assert _git(folder, "branch", "--show-current") == "quick-edit-1"
    assert _git(folder, "log", "--format=%s", "main") == "Start"
    assert _git(folder, "status", "--porcelain") == ""


async def test_what_is_ignored_is_not_part_of_the_work(
    source: GitAppSource, folder: Path, checkout: SourceCheckout
) -> None:
    """Unless the app has it already."""
    (folder / "some.log").write_text("x")
    (folder / "b.txt").write_text("b")
    (folder / "kept.txt").write_text("still kept")

    assert await _changed(source, checkout) == ["b.txt", "kept.txt"]


@pytest.mark.parametrize(
    "commands",
    [
        ["add --all"],
        ["add --all", "commit --quiet --message=Mine"],
        ["checkout --quiet -b other", "add --all", "commit --quiet --message=Mine"],
        ["add --all", "commit --quiet --message=Mine", "checkout --quiet --detach"],
        ["add --all", "commit --quiet --message=Mine", "branch --force main HEAD"],
    ],
)
async def test_it_does_not_matter_what_they_do_with_git(
    source: GitAppSource,
    folder: Path,
    checkout: SourceCheckout,
    commands: list[str],
) -> None:
    """What counts is the files. What they did is as they left it."""
    (folder / "b.txt").write_text("b")
    for one in commands:
        _git(folder, *one.split())
    before = _git(folder, "status", "--porcelain=v2", "--branch")

    assert await _changed(source, checkout) == ["b.txt"]

    assert _git(folder, "status", "--porcelain=v2", "--branch") == before


async def test_a_lock_that_was_left_does_not_matter(
    source: GitAppSource, folder: Path, checkout: SourceCheckout
) -> None:
    """A git that was stopped leaves one."""
    (folder / ".git" / "index.lock").write_text("")
    (folder / "b.txt").write_text("b")

    assert await _changed(source, checkout) == ["b.txt"]


async def test_no_hook_runs(
    source: GitAppSource, folder: Path, checkout: SourceCheckout
) -> None:
    """Those are for whoever works there, and could fail."""
    hooks = folder / ".git" / "hooks"
    hooks.mkdir(exist_ok=True)
    for name in ("pre-commit", "post-commit", "commit-msg"):
        (hooks / name).write_text("#!/bin/sh\nexit 1\n")
        (hooks / name).chmod(0o755)
    (folder / "b.txt").write_text("b")

    assert await _changed(source, checkout) == ["b.txt"]


async def test_there_can_be_too_much(
    folder: Path, checkout: SourceCheckout, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Then whoever works there says so, instead of sending it."""
    monkeypatch.setattr("octopon.core.apps.sub.source.bundle.MAX_WORK_SIZE", 100)
    (folder / "b.txt").write_text("b")
    with pytest.raises(InputValidationError, match="too large to keep"):
        await checkout.pack_work()
