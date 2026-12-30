"""The framework names nothing of the products that are built on it.

It could serve any project. What only the core knows reaches it through something that the core
fills in. So no name, string or comment there, tests included, has a product, one of its concepts
or one of its third parties. It is a copy of Thrive's, so the words of both products are here.
"""

import io
import re
import tokenize
from collections.abc import Iterator

from repository import ROOT, repo_files

_PRODUCTS = re.compile(
    # Thrive
    r"\b(thrive|get-thriving|universes?|workspaces?|stripe|algolia|resend)\b"
    r"|jupiter[._]core\b"
    # ThoughtForge
    r"|\b(thought ?forge|octopon|forge|organi[sz]ations?|invites?|previews?|quick ?edits?)\b",
    re.IGNORECASE,
)


def _words() -> Iterator[tuple[str, int, str]]:
    """Each name, string and comment: its file, its line and its text."""
    for path in repo_files("src/alib/py/framework/*.py"):
        source = io.StringIO((ROOT / path).read_text())
        for token in tokenize.generate_tokens(source.readline):
            if token.type == tokenize.NAME:
                # `workspace_id` names a workspace as much as `workspace` does.
                yield path, token.start[0], token.string.replace("_", " ")
            elif token.type in (
                tokenize.STRING,
                tokenize.FSTRING_MIDDLE,
                tokenize.COMMENT,
            ):
                yield path, token.start[0], token.string


def test_finds_the_framework() -> None:
    """A check that finds nothing checks nothing."""
    assert sum(1 for _ in _words()) > 50000


def test_names_no_product() -> None:
    """Fails with each place that has a word of a product."""
    wrong = [
        f"{path}:{line} {match[0]}"
        for path, line, text in _words()
        for match in _PRODUCTS.finditer(text)
    ]
    assert wrong == [], f"the framework is no place for these: {wrong}"
