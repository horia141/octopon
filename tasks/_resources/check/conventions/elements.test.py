"""The status of each element of the spec, design and stack fits the change it names."""

import re

import pytest
from change import all_changes
from repository import ROOT, mapping, read_yaml, repo_files

_FRONT_MATTER = re.compile(r"\A---\n(.*?\n)---\n", re.DOTALL)
_INLINE = re.compile(r"\((planned|changing), (\d{4})\)")

_FOLDERS = ("spec/features", "spec/concepts", "design")
_DESCRIPTION = ("spec/*.md", "design/*.md", "stack/*.md", "legal/*.md")


def _files() -> dict[str, dict[str, object]]:
    """What each file that is an element says about itself at its top."""
    found: dict[str, dict[str, object]] = {}
    for path in repo_files(*(f"{folder}/*.md" for folder in _FOLDERS)):
        if not path.endswith("/README.md"):
            match = _FRONT_MATTER.match((ROOT / path).read_text())
            found[path] = read_yaml(match[1]) if match else {}
    return found


def _components() -> dict[str, dict[str, object]]:
    """What each component of the stack says about itself."""
    stack = read_yaml((ROOT / "stack/components.yaml").read_text())
    return {
        f"component {name}": mapping(value)
        for name, value in mapping(stack.get("components")).items()
    }


_STATUS_OF_CHANGE = {change.number: change.status for change in all_changes()}


@pytest.mark.parametrize(
    ("name", "element"), [*_files().items(), *_components().items()]
)
def test_status_fits_its_change(name: str, element: dict[str, object]) -> None:
    """What is not built names an approved change that is still to build it."""
    assert element.get("status") in (
        "planned",
        "changing",
        "built",
    ), f"{name} has no such status"
    if element["status"] != "built":
        change = element.get("change")
        assert (
            _STATUS_OF_CHANGE.get(str(change)) == "approved"
        ), f"{name} waits for change {change}, which is not approved and unfinished"


@pytest.mark.parametrize("path", repo_files(*_DESCRIPTION))
def test_what_is_planned_in_words_names_an_approved_change(path: str) -> None:
    """The same for a rule or a sentence, which says `(planned, 0002)` at its end."""
    for status, change in _INLINE.findall((ROOT / path).read_text()):
        assert (
            _STATUS_OF_CHANGE.get(change) == "approved"
        ), f"{path} has something {status} by {change}"


@pytest.mark.parametrize(("name", "component"), _components().items())
def test_what_is_built_is_there(name: str, component: dict[str, object]) -> None:
    """A component is planned for as long as its folder is not there, and no longer."""
    there = (ROOT / str(component.get("path"))).is_dir()
    assert there == (
        component.get("status") != "planned"
    ), f"{name} at {component.get('path')}"


def test_components_connect_to_what_is_there() -> None:
    """A connection leads to another component, or to something external."""
    stack = read_yaml((ROOT / "stack/components.yaml").read_text())
    components, external = mapping(stack.get("components")), mapping(
        stack.get("external")
    )
    for name, component in components.items():
        connections = mapping(component).get("connections")
        assert isinstance(connections, list), f"{name} has no connections"
        for connection in connections:
            assert connection["to"] in {
                *components,
                *external,
            }, f"{name} connects to {connection['to']}"
