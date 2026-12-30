"""Tests for finding a file in a directory or the nearest parent that has it."""

from pathlib import Path

import pytest
from jupiter.framework.utils.find_up_the_dir_tree import find_up_the_dir_tree


@pytest.fixture()
def tree(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A project with a config at its root and one in a service, run from the root."""
    (tmp_path / "Config.global").write_text("")
    service = tmp_path / "src" / "service"
    (service / "code").mkdir(parents=True)
    (service / "Config.project").write_text("")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_the_file_in_the_directory_itself_is_found(tree: Path) -> None:
    start = tree / "src" / "service"

    assert find_up_the_dir_tree(start, "Config.project") == (
        tree / "src/service/Config.project"
    )


def test_the_nearest_parent_with_the_file_has_it(tree: Path) -> None:
    start = tree / "src" / "service" / "code"

    assert find_up_the_dir_tree(start, "Config.project") == (
        tree / "src/service/Config.project"
    )
    assert find_up_the_dir_tree(start, "Config.global") == tree / "Config.global"


def test_it_does_not_matter_where_the_program_runs(
    tree: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The file can be above that, and the start can be relative to it."""
    monkeypatch.chdir(tree / "src" / "service")

    assert find_up_the_dir_tree(Path("code"), "Config.global") == tree / "Config.global"


def test_a_file_that_no_parent_has_is_an_error(tree: Path) -> None:
    with pytest.raises(Exception, match="missing config file Config.secret"):
        find_up_the_dir_tree(tree / "src" / "service" / "code", "Config.secret")
