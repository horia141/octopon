"""Links between the documents lead somewhere."""

import re

import pytest
from repository import ROOT, repo_files

_LINK = re.compile(r"\]\(([^)\s]+)\)")
# A link in there is only an example.
_CODE = re.compile(r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)", re.DOTALL)
_ELSEWHERE = re.compile(r"[a-z]+:|#")


@pytest.mark.parametrize("path", repo_files("*.md"))
def test_links_lead_somewhere(path: str) -> None:
    """Each link to a file or folder of the repository."""
    text = _CODE.sub("", (ROOT / path).read_text())
    links = [
        link.split("#")[0] for link in _LINK.findall(text) if not _ELSEWHERE.match(link)
    ]
    assert [link for link in links if not ((ROOT / path).parent / link).exists()] == []
