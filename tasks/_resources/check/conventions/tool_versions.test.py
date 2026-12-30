"""The tools and images have fixed versions, so that everybody has the same ones."""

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


def test_images_have_fixed_versions() -> None:
    """The same for the images that an instance runs, in `src/Config.global`."""
    lines = (ROOT / "src/Config.global").read_text().splitlines()
    versions = dict(
        line.split("=", 1) for line in lines if re.match(r"\w+_VERSION=", line)
    )
    assert versions
    assert {
        name: version
        for name, version in versions.items()
        if not re.fullmatch(r"\d+\.\d+(\.\d+)?", version)
    } == {}
