"""Each template is complete, and has a new version whenever it changes."""

import hashlib
import re
import subprocess
import tomllib
from pathlib import Path

import pytest
from repository import ROOT, read_yaml, repo_files

_FOLDERS = sorted(path.parent for path in (ROOT / "templates").glob("*/template.yaml"))
# What everybody has before they start something, and what CI fetches for this.
_BEFORE = "origin/main"

each_template = pytest.mark.parametrize("folder", _FOLDERS, ids=lambda it: it.name)


def _checksum(folder: Path) -> str:
    """Of what an app gets: the name of each file, whether it is a program, and its content."""
    checksum = hashlib.sha256()
    for name in repo_files(f"{folder.relative_to(ROOT)}/files"):
        path = ROOT / name
        is_program = bool(path.stat().st_mode & 0o100)
        content = hashlib.sha256(path.read_bytes()).hexdigest()
        checksum.update(f"{path.relative_to(folder)} {is_program} {content}\n".encode())
    return checksum.hexdigest()


def _version(about: dict[str, object]) -> tuple[int, ...]:
    return tuple(int(number) for number in str(about["version"]).split("."))


def test_finds_the_templates() -> None:
    """A check that finds nothing checks nothing."""
    assert _FOLDERS


@each_template
def test_has_a_new_version_if_it_changed(folder: Path) -> None:
    """An app remembers the version it was made from, so that has to mean something."""
    source = folder / "template.yaml"
    about = read_yaml(source.read_text())
    checksum = _checksum(folder)
    assert about.get("checksum") == checksum, (
        f"{folder.name} changed: give it a new version, unless it has one already, "
        f"and the checksum {checksum}"
    )
    shown = subprocess.run(
        ["git", "show", f"{_BEFORE}:{source.relative_to(ROOT)}"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if shown.returncode == 0:
        before = read_yaml(shown.stdout)
        assert before["checksum"] == checksum or _version(before) < _version(
            about
        ), f"{folder.name} changed since {_BEFORE}: give it a new version"


@each_template
def test_has_the_tasks_of_every_app(folder: Path) -> None:
    """And each can be run."""
    for task in ("install", "check", "lint/fix", "test"):
        script = folder / "files" / "tasks" / f"{task}.sh"
        assert script.is_file(), task
        assert script.stat().st_mode & 0o100, f"{task} is not executable"


@each_template
def test_has_fixed_versions_of_its_tools(folder: Path) -> None:
    """Or an app could break without anybody changing anything."""
    tools = tomllib.loads((folder / "files" / "mise.toml").read_text())["tools"]
    assert {
        name: version
        for name, version in tools.items()
        if not re.fullmatch(r"\d+\.\d+\.\d+", str(version))
    } == {}


@each_template
def test_says_what_an_app_is_described_with(folder: Path) -> None:
    """The same places as ThoughtForge has for itself."""
    for name in ("AGENTS.md", "README.md", "stack/components.yaml"):
        assert (folder / "files" / name).is_file(), name
    for name in ("changes", "design", "legal", "spec", "stack"):
        assert (folder / "files" / name / "README.md").is_file(), name
