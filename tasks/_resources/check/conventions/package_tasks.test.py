"""Each package has its tasks, and all packages are checked in the same way."""

import tomllib

from repository import ROOT, repo_files

_PYTHON = [
    path.removesuffix("/pyproject.toml") for path in repo_files("src/**/pyproject.toml")
]
_TYPESCRIPT = [
    path.removesuffix("/package.json")
    for path in repo_files("src/**/package.json", "gen/**/package.json")
]
_PACKAGES = sorted([*_PYTHON, *_TYPESCRIPT])


def _tasks(package: str) -> dict[str, object]:
    """The tasks of a package, as they are written for every package."""
    text = (ROOT / package / "package.mise.toml").read_text()
    text = text.replace(f"package:{package.replace('/', ':')}:", "package:<it>:")
    return tomllib.loads(text.replace(package, "<it>"))


def test_the_tasks_of_each_package_are_known_to_mise() -> None:
    """It finds only those that `mise.toml` lists."""
    config = tomllib.loads((ROOT / "mise.toml").read_text())
    listed = [
        path
        for path in config["task_config"]["includes"]
        if path.endswith("/package.mise.toml")
    ]
    assert sorted(listed) == [f"{package}/package.mise.toml" for package in _PACKAGES]


def test_python_packages_have_the_same_tasks() -> None:
    """A linter that is missing for one would never say so. A package may have more tasks."""
    first = _PYTHON[0]
    expected = _tasks(first)
    assert {"package:<it>:lint", "package:<it>:fix", "package:<it>:test"} <= set(
        expected
    )
    for package in _PYTHON[1:]:
        tasks = _tasks(package)
        assert {
            name: tasks.get(name) for name in expected
        } == expected, f"the tasks of {package} differ from those of {first}"


def test_everything_in_src_and_gen_is_checked() -> None:
    """The tasks of the root leave them out, so what is there has to be in a package."""
    assert [
        path
        for path in repo_files(
            *(
                f"{top}/*.{kind}"
                for top in ("src", "gen")
                for kind in ("py", "toml", "md")
            )
        )
        if not path.startswith(tuple(f"{package}/" for package in _PACKAGES))
    ] == []
