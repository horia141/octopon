"""The tools have fixed versions, so that everybody has the same ones."""

import re
import tomllib

from repository import ROOT


def test_tools_have_fixed_versions() -> None:
    """Not `latest`, and not only the first number."""
    tools = tomllib.loads((ROOT / "mise.toml").read_text())["tools"]
    assert {
        name: version
        for name, version in tools.items()
        if not re.fullmatch(r"\d+\.\d+(\.\d+)?", str(version))
    } == {}
