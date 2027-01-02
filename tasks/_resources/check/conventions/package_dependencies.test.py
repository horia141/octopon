"""Each package imports only the packages below it, and each module of the core only its own.

From the bottom: the framework, which could serve any project; the core, which is ThoughtForge;
and the programs, which run the core. The browser tests use the programs as people do, so they
import nothing of ours. A new package has to be placed in `_PACKAGES`, which is the
moment to decide where it sits.

The core has modules that may become services of their own one day. So one of them reaches another
only through what that has in its `public` package, as it would reach a service through its API.
"""

import ast
import functools
import re
import tomllib
from pathlib import PurePosixPath

import pytest
from repository import ROOT, repo_files

_FRAMEWORK = "src/alib/py/framework"
_CORE = "src/core"
_AGENT_WORKER = "src/agent-worker"
_WEBAPI = "src/webapi/srv"
_WEBAPI_CLEAR_ABANDONED_USERS = "src/webapi/clear-abandoned-users-do-all"
_WEBAPI_FINISH_APPS = "src/webapi/finish-apps-do-all"
_WEBAPI_GC = "src/webapi/gc-do-all"
_WEBAPI_RUNS = "src/webapi/runs"
_WEBAPI_SYNC_APPLE_USER_DATA = "src/webapi/sync-apple-user-data-do-all"
_WEBAPI_SYNC_GOOGLE_USER_DATA = "src/webapi/sync-google-user-data-do-all"
_ITESTS = "itests"

_FILES = ("src/*.py", f"{_ITESTS}/*.py")

# What each Python package, by its folder, may import of the others.
_PACKAGES: dict[str, set[str]] = {
    _FRAMEWORK: set(),
    _CORE: {_FRAMEWORK},
    _AGENT_WORKER: {_FRAMEWORK, _CORE},
    _WEBAPI: {_FRAMEWORK, _CORE},
    _WEBAPI_CLEAR_ABANDONED_USERS: {_FRAMEWORK, _CORE},
    _WEBAPI_FINISH_APPS: {_FRAMEWORK, _CORE},
    _WEBAPI_GC: {_FRAMEWORK, _CORE},
    _WEBAPI_RUNS: {_FRAMEWORK, _CORE},
    _WEBAPI_SYNC_APPLE_USER_DATA: {_FRAMEWORK, _CORE},
    _WEBAPI_SYNC_GOOGLE_USER_DATA: {_FRAMEWORK, _CORE},
    _ITESTS: set(),
}

# The modules that the architecture names. Some of them are still to come.
_MODULES = ("users", "apps", "app_source", "builder")
_IN_MODULE = re.compile(rf"octopon\.core\.({'|'.join(_MODULES)})(?:\.(\w+))?(?:\.|$)")


def _package_of(path: str) -> str | None:
    return next((one for one in _PACKAGES if path.startswith(f"{one}/")), None)


def _module_name(path: str, package: str) -> str:
    parts = PurePosixPath(path).relative_to(package).with_suffix("").parts
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


@functools.cache
def _names() -> dict[str, str]:
    """The package that has each of our modules, by the name that it is imported with."""
    return {
        _module_name(path, package): package
        for path in repo_files(*_FILES)
        if (package := _package_of(path)) and ".test." not in path
    }


def _package_of_import(name: str) -> str | None:
    """The package that something imported is in, if it is one of ours."""
    parts = name.split(".")
    longest_first = (".".join(parts[:end]) for end in range(len(parts), 0, -1))
    return next((_names()[one] for one in longest_first if one in _names()), None)


@functools.cache
def _imports() -> tuple[tuple[str, int, str], ...]:
    """Each import of something of ours: its file, its line, and what it is."""
    found = []
    for path in repo_files(*_FILES):
        for node in ast.walk(ast.parse((ROOT / path).read_text(), path)):
            names: list[str] = []
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                names = [f"{node.module}.{alias.name}" for alias in node.names]
            found += [
                (path, node.lineno, name)
                for name in names
                if isinstance(node, ast.Import | ast.ImportFrom)
                and _package_of_import(name)
            ]
    return tuple(found)


def _reaches_into(importer: str, imported: str) -> bool:
    """Whether one module of the core imports what another keeps to itself."""
    ours, theirs = _IN_MODULE.match(importer), _IN_MODULE.match(imported)
    return bool(ours and theirs and ours[1] != theirs[1] and theirs[2] != "public")


def test_every_package_is_placed() -> None:
    """A new one says what it may import, and one that is gone leaves the list."""
    folders = [
        path.removesuffix("/pyproject.toml")
        for path in repo_files("src/**/pyproject.toml", "itests/pyproject.toml")
    ]
    assert sorted(_PACKAGES) == folders


def test_finds_the_imports() -> None:
    """A check that finds nothing checks nothing."""
    assert len(_imports()) > 1000


@pytest.mark.parametrize("package", _PACKAGES)
def test_imports_only_what_is_below(package: str) -> None:
    """Fails with each import of a package that this one may not use."""
    wrong = [
        f"{path}:{line} {name}"
        for path, line, name in _imports()
        if _package_of(path) == package
        and _package_of_import(name) not in {package, *_PACKAGES[package]}
    ]
    assert wrong == [], f"{package} may import only {_PACKAGES[package]}: {wrong}"


@pytest.mark.parametrize("package", _PACKAGES)
def test_declares_what_it_imports(package: str) -> None:
    """Its `pyproject.toml` has the packages of ours that it uses, and no others."""
    project = {
        one: tomllib.loads((ROOT / one / "pyproject.toml").read_text())["project"]
        for one in _PACKAGES
    }
    declared = {
        one
        for one in _PACKAGES
        if project[one]["name"] in project[package]["dependencies"]
    }
    used = {
        _package_of_import(name)
        for path, _, name in _imports()
        if _package_of(path) == package
    }
    assert declared == used - {package}


@pytest.mark.parametrize(
    ("importer", "imported", "wrong"),
    [
        ("octopon.core.apps.root", "octopon.core.users.root.User", True),
        ("octopon.core.apps.root", "octopon.core.users", True),
        ("octopon.core.apps.root", "octopon.core.users.public.OrganisationRole", False),
        ("octopon.core.apps.root", "octopon.core.apps.name.AppName", False),
        ("octopon.core.apps.root", "octopon.core.env.Env", False),
        ("octopon.webapi.main", "octopon.core.users.root.User", False),
    ],
)
def test_knows_what_reaches_into_a_module(
    importer: str, imported: str, wrong: bool
) -> None:
    """The rule itself, also for what no module does."""
    assert _reaches_into(importer, imported) == wrong


def test_modules_reach_each_other_through_what_is_public() -> None:
    """Fails with each import of what another module keeps to itself."""
    wrong = [
        f"{path}:{line} {name}"
        for path, line, name in _imports()
        if (package := _package_of(path))
        and _reaches_into(_module_name(path, package), name)
    ]
    assert wrong == [], f"import what is in the public package instead: {wrong}"
