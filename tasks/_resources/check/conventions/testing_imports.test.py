"""No program has what only tests use.

The builders and fakes of tests are in packages named `testing`, next to the code they are for.
They make up data and skip checks, so only tests import them, and other modules of `testing`.
"""

import ast
import re
from collections.abc import Iterator
from pathlib import Path

from repository import ROOT, repo_files

# A module of ours in a `testing` package, such as `jupiter.framework.testing.sample`.
_TESTING = re.compile(r"(jupiter|octopon)\.(\w+\.)*testing(\.|$)")


def _is_for_tests(path: str) -> bool:
    """Tests, and what is there for them."""
    parts = Path(path).parts
    return "testing" in parts or ".test." in parts[-1] or parts[-1] == "conftest.py"


def _imports() -> Iterator[tuple[str, int, str]]:
    """Each import of a program: its file, its line, and the module."""
    for path in repo_files("src/*.py"):
        if _is_for_tests(path):
            continue
        for node in ast.walk(ast.parse((ROOT / path).read_text(), path)):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    yield path, node.lineno, alias.name
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                yield path, node.lineno, node.module
                # `from jupiter.framework import testing` is one too.
                for alias in node.names:
                    yield path, node.lineno, f"{node.module}.{alias.name}"


def test_finds_the_imports() -> None:
    """A check that finds nothing checks nothing."""
    assert sum(1 for _ in _imports()) > 1000


def test_no_program_imports_what_is_for_tests() -> None:
    """Fails with each place that does."""
    wrong = sorted(
        {f"{path}:{line}" for path, line, name in _imports() if _TESTING.match(name)}
    )
    assert wrong == [], f"only tests may import a testing package: {wrong}"
