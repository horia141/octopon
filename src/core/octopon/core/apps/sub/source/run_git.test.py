"""Tests for running git."""

from pathlib import Path

import pytest
from octopon.core.apps.sub.source import run_git as run_git_module
from octopon.core.apps.sub.source.run_git import run_git


async def test_it_gives_back_what_git_says() -> None:
    """Of something long it is only as much as somebody wants to know, and a bit more."""
    content = b"x" * 1000
    blob = await run_git("hash-object", "--stdin", stdin=content)

    assert len(blob.strip()) == 40
    assert await run_git("version", at_most=2) == b"git"


async def test_it_says_what_went_wrong() -> None:
    """In the words of git."""
    with pytest.raises(Exception, match="git failed: .*not-there"):
        await run_git("-C", "/not-there", "status")


async def test_it_can_have_more_settings(tmp_path: Path) -> None:
    """And has none of whoever runs us."""
    said = await run_git(
        *("var", "GIT_AUTHOR_IDENT"),
        more_env={
            "GIT_AUTHOR_NAME": "Ada",
            "GIT_AUTHOR_EMAIL": "",
            "HOME": str(tmp_path),
        },
    )

    assert said.startswith(b"Ada <> ")


async def test_it_does_not_wait_forever(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A git that hangs is stopped."""
    (tmp_path / "git").write_text("#!/bin/sh\nexec /bin/sleep 60\n")
    (tmp_path / "git").chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.setattr(run_git_module, "_TIMEOUT_SECONDS", 0.05)

    with pytest.raises(TimeoutError):
        await run_git("version")
