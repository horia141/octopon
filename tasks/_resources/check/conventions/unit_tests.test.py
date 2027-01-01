"""Each source file has its test file, and each test file its source file."""

import re
from pathlib import PurePosixPath

from repository import ROOT, repo_files

_TEST = re.compile(r"\.test\.(py|tsx?|js)$")
_SUFFIX = re.compile(r"(\.test)?\.(py|tsx?|js)$")

# What has no logic of its own to test, or is what tests are built on.
_WITHOUT_TEST = (
    "**/__init__.py",
    "**/conftest.py",
    "**/*.d.ts",
    "**/*.config.ts",
    "**/testing/**",
    "**/migrations/**",
)

# How a file that only wires a program together says so, near its top.
_WIRING = re.compile(r"^(#|//) Wiring: \S", re.MULTILINE)

# A TypeScript file of which all that starts a line is one of these only has types, and is gone
# once it is compiled.
_NOT_OF_A_TYPE = re.compile(
    r"^(?!import type |export type |export interface |interface |type |declare |//|/\*| |}|$)",
    re.MULTILINE,
)


def _key(path: str) -> tuple[str, str]:
    """What a source file and its test have in common: the name, and the language."""
    return _SUFFIX.sub("", path), "py" if path.endswith(".py") else "ts"


def _needs_test(path: str) -> bool:
    if any(PurePosixPath(path).full_match(pattern) for pattern in _WITHOUT_TEST):
        return False
    text = (ROOT / path).read_text()
    if not path.endswith(".py") and not _NOT_OF_A_TYPE.search(text):
        return False
    return not _WIRING.search(text)


_FILES = repo_files("src/*.py", "src/*.ts", "src/*.tsx", "src/*.js")
_TESTS = [path for path in _FILES if _TEST.search(path)]
_SOURCES = [path for path in _FILES if not _TEST.search(path)]


def test_each_source_file_has_a_test_file() -> None:
    """`foo.py` is tested by `foo.test.py`, next to it."""
    tested = {_key(path) for path in _TESTS}
    assert [
        path for path in _SOURCES if _key(path) not in tested and _needs_test(path)
    ] == []


def test_each_test_file_has_a_source_file() -> None:
    """A test file with nothing next to it tests something that moved or is gone."""
    sources = {_key(path) for path in _SOURCES}
    assert [path for path in _TESTS if _key(path) not in sources] == []
