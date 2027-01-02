"""Tests for files in a folder on the disk."""

from pathlib import Path

import pytest
from jupiter.framework.object_store.impl.folder import FolderObjectStore
from jupiter.framework.object_store.object_store import ObjectNotFoundError


@pytest.fixture()
def store(tmp_path: Path) -> FolderObjectStore:
    """One whose folder is not there yet."""
    return FolderObjectStore(tmp_path / "files")


async def test_a_file_is_there_once_it_is_saved(
    store: FolderObjectStore, tmp_path: Path
) -> None:
    """With nothing else next to it. Saving it again is fine."""
    await store.save("runs/1/a.txt", b"Hello")
    await store.save("runs/1/a.txt", b"Hello again")

    assert await store.load("runs/1/a.txt") == b"Hello again"
    assert [path.name for path in (tmp_path / "files/runs/1").iterdir()] == ["a.txt"]


async def test_a_file_that_is_not_there_is_not_found(store: FolderObjectStore) -> None:
    """Nobody saved it."""
    with pytest.raises(ObjectNotFoundError, match=r"runs/1/a\.txt"):
        await store.load("runs/1/a.txt")


async def test_there_is_nothing_of_a_file_that_could_not_be_saved(
    store: FolderObjectStore, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Here the disk is full."""

    def full(_: int) -> None:
        raise OSError("No space left on device")

    monkeypatch.setattr("os.fsync", full)
    with pytest.raises(OSError, match="No space left"):
        await store.save("runs/1/a.txt", b"Hello")

    assert list((tmp_path / "files/runs/1").iterdir()) == []


async def test_all_files_of_something_can_be_deleted(store: FolderObjectStore) -> None:
    """Those of others stay, also if their names start the same."""
    for key in ("runs/1/a.txt", "runs/1/b/c.txt", "runs/10/a.txt"):
        await store.save(key, b"Hello")

    await store.remove_all("runs/1")
    await store.remove_all("runs/2")

    with pytest.raises(ObjectNotFoundError):
        await store.load("runs/1/b/c.txt")
    assert await store.load("runs/10/a.txt") == b"Hello"


@pytest.mark.parametrize(
    "key", ["", "/etc/hosts", "../a", "runs/../../a", "a//b", ".a"]
)
async def test_no_key_leads_out_of_the_folder(
    store: FolderObjectStore, key: str
) -> None:
    """Nobody should ever ask for one that does."""
    with pytest.raises(Exception, match="No file can have the key"):
        await store.load(key)
