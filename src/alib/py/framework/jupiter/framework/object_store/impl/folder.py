"""Files in a folder on the disk."""

import asyncio
import os
import re
import shutil
import tempfile
from pathlib import Path
from typing import Final

from jupiter.framework.object_store.object_store import ObjectNotFoundError, ObjectStore

# Nothing that leads out of the folder, or is hidden in it.
_KEY_RE: Final[re.Pattern[str]] = re.compile(r"\w[\w.-]*(/\w[\w.-]*)*", re.ASCII)


class FolderObjectStore(ObjectStore):
    """Files in a folder on the disk."""

    _folder: Final[Path]

    def __init__(self, folder: Path) -> None:
        """Constructor. The folder is made with the first file."""
        self._folder = folder

    async def save(self, key: str, content: bytes) -> None:
        """Save a file."""
        await asyncio.to_thread(self._save, self._path(key), content)

    async def load(self, key: str) -> bytes:
        """What is in a file."""
        try:
            return await asyncio.to_thread(self._path(key).read_bytes)
        except FileNotFoundError as err:
            raise ObjectNotFoundError(f"There is no file {key}") from err

    async def remove_all(self, folder: str) -> None:
        """Delete all files whose keys start with these names."""
        await asyncio.to_thread(
            shutil.rmtree, self._path(folder), ignore_errors=True  # It may not be there
        )

    def _path(self, key: str) -> Path:
        if not _KEY_RE.fullmatch(key):
            raise Exception(f"No file can have the key {key!r}")
        return self._folder / key

    @staticmethod
    def _save(path: Path, content: bytes) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        # It gets its name once it is complete, so nobody reads half of it.
        handle, unfinished = tempfile.mkstemp(dir=path.parent, prefix=".unfinished-")
        try:
            with os.fdopen(handle, "wb") as file:
                file.write(content)
                file.flush()
                os.fsync(file.fileno())
            Path(unfinished).replace(path)
        finally:
            Path(unfinished).unlink(missing_ok=True)
