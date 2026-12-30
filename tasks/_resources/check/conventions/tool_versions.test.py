"""The tools and local services have fixed versions, so that everybody has the same ones."""

import re
import tomllib

from repository import ROOT, mapping, read_yaml


def test_tools_have_fixed_versions() -> None:
    """Not `latest`, and not only the first number."""
    tools = tomllib.loads((ROOT / "mise.toml").read_text())["tools"]
    assert {
        name: version
        for name, version in tools.items()
        if not re.fullmatch(r"\d+\.\d+(\.\d+)?", str(version))
    } == {}


def test_services_have_fixed_versions() -> None:
    """The same for the images in `compose.yaml`."""
    services = mapping(read_yaml((ROOT / "compose.yaml").read_text())["services"])
    images = {name: mapping(service).get("image") for name, service in services.items()}
    assert images
    assert {
        name: image
        for name, image in images.items()
        if not re.fullmatch(r"[^:]+:\d+\.\d+(\.\d+)?", str(image))
    } == {}
