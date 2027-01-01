"""Each package has its tasks, and all packages are checked in the same way."""

import tomllib

import pytest
from repository import ROOT, repo_files

_PYTHON = [
    path.removesuffix("/pyproject.toml")
    for path in repo_files("src/**/pyproject.toml", "itests/pyproject.toml")
]
_TYPESCRIPT = [
    path.removesuffix("/package.json")
    for path in repo_files("src/**/package.json", "gen/**/package.json")
]
# Without the client, which is generated.
_WRITTEN_TYPESCRIPT = [path for path in _TYPESCRIPT if path.startswith("src/")]
_IN_BOTH = set(_PYTHON) & set(_TYPESCRIPT)
# It is tests, so it has none of its own for `test` to run.
_ITESTS = "itests"
_PACKAGES = sorted({*_PYTHON, *_TYPESCRIPT})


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


def _steps(task: object) -> list[str]:
    """What a task runs, one after the other."""
    assert isinstance(task, dict), "there is no such task"
    run = task.get("run", [])
    return [run] if isinstance(run, str) else run


@pytest.mark.parametrize("packages", [_PYTHON, _WRITTEN_TYPESCRIPT])
def test_packages_in_a_language_have_the_same_tasks(packages: list[str]) -> None:
    """A linter that is missing for one would never say so.

    A package may have more tasks, and its tasks may do more. The core does, as it is in both
    languages. The first package is one that is only in this one.
    """
    first = next(one for one in packages if one not in {*_IN_BOTH, _ITESTS})
    expected = _tasks(first)
    assert {"package:<it>:lint", "package:<it>:fix", "package:<it>:test"} <= set(
        expected
    )
    for package in packages:
        tasks = _tasks(package)
        for name, task in expected.items():
            if package == _ITESTS and name == "package:<it>:test":
                continue
            assert set(_steps(task)) <= set(
                _steps(tasks.get(name))
            ), f"{name} of {package} does less than that of {first}"


def test_everything_in_a_folder_of_packages_is_checked() -> None:
    """The tasks of the root leave them out, so what is there has to be in a package."""
    assert [
        path
        for path in repo_files(
            *(
                f"{top}/*.{kind}"
                for top in ("src", "gen", _ITESTS)
                for kind in ("py", "ts", "tsx", "mts", "js", "toml", "md")
            )
        )
        if not path.startswith(tuple(f"{package}/" for package in _PACKAGES))
    ] == []
