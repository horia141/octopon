"""Tests for reading the config files."""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from forge.core.load_config_files import load_config_files


@pytest.fixture(autouse=True)
def _environment(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """An environment that is thrown away, with what this machine sets taken out."""
    with monkeypatch.context() as patched:
        patched.setattr(os, "environ", os.environ.copy())
        for name in ("SHARED", "OWN", "KEY"):
            os.environ.pop(name, None)
        yield


@pytest.fixture()
def package(tmp_path: Path) -> Path:
    """Where the code of a program is, a few folders below its config."""
    (tmp_path / "Config.global").write_text('SHARED="for all"\n')
    (tmp_path / "program/code").mkdir(parents=True)
    (tmp_path / "program/Config.project").write_text("OWN=1\nKEY=FAKEFAKE\n")
    return tmp_path / "program/code"


def test_reads_what_is_shared_and_what_is_its_own(package: Path) -> None:
    """Without a secret file, a key is a fake one."""
    load_config_files(package)
    assert os.environ["SHARED"] == "for all"
    assert os.environ["OWN"] == "1"
    assert os.environ["KEY"] == "FAKEFAKE"


def test_what_is_set_wins(package: Path) -> None:
    """Over both of the files that are in git."""
    os.environ["SHARED"] = "mine"
    os.environ["OWN"] = "2"
    load_config_files(package)
    assert os.environ["SHARED"] == "mine"
    assert os.environ["OWN"] == "2"


def test_a_real_key_wins(package: Path) -> None:
    """Over the fake one, and only that."""
    (package.parent / "Config.project.secret").write_text("KEY=real\n")
    load_config_files(package)
    assert os.environ["KEY"] == "real"
    assert os.environ["OWN"] == "1"
