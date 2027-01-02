"""The tools and images have fixed versions, so that everybody has the same ones."""

import re
import tomllib

from repository import ROOT


def test_tools_have_fixed_versions() -> None:
    """Not `latest`, and not only the first number."""
    tools = tomllib.loads((ROOT / "mise.toml").read_text())["tools"]
    # One that says more than its version, such as where it is for, is a table.
    versions = {
        name: tool["version"] if isinstance(tool, dict) else tool
        for name, tool in tools.items()
    }
    assert {
        name: version
        for name, version in versions.items()
        if not re.fullmatch(r"\d+\.\d+(\.\d+)?", str(version))
    } == {}


def test_agents_have_the_tools_of_the_templates() -> None:
    """They are in the image already, so they need not be downloaded for each change to an app."""
    image = ROOT / "src/agent-worker/image.mise.toml"
    there = tomllib.loads(image.read_text())["tools"]
    locked = tomllib.loads(image.with_suffix(".lock").read_text())["tools"]
    assert {
        name: [it["version"] for it in these] for name, these in locked.items()
    } == {name: [version] for name, version in there.items()}
    for template in (ROOT / "templates").glob("*/files/mise.toml"):
        assert tomllib.loads(template.read_text())["tools"].items() <= there.items()


def _image_versions() -> dict[str, str]:
    """The images that an instance runs, in `src/Config.global`."""
    lines = (ROOT / "src/Config.global").read_text().splitlines()
    return dict(line.split("=", 1) for line in lines if re.match(r"\w+_VERSION=", line))


def test_images_have_fixed_versions() -> None:
    """The same for the images that an instance runs."""
    versions = _image_versions()
    assert versions
    assert {
        name: version
        for name, version in versions.items()
        if not re.fullmatch(r"\d+\.\d+(\.\d+)?", version)
    } == {}


def test_tests_have_the_postgres_that_an_instance_runs() -> None:
    """What the unit tests start comes from mise, and what an instance runs is an image."""
    tools = tomllib.loads((ROOT / "mise.toml").read_text())["tools"]
    assert tools["postgres"] == _image_versions()["POSTGRES_VERSION"]
