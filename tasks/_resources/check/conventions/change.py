"""The changes in the repository, as `changes/README.md` describes them."""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from repository import ROOT, mapping, read_yaml

STATUSES: Final[tuple[str, ...]] = ("draft", "approved", "done", "rejected")

_NAME: Final[re.Pattern[str]] = re.compile(r"(\d{4})\.[a-z0-9]+(-[a-z0-9]+)*")


@dataclass(frozen=True)
class Change:
    """One folder in `changes`."""

    folder: Path

    @property
    def number(self) -> str | None:
        """Its number, or none if the folder is not named like a change."""
        match = _NAME.fullmatch(self.folder.name)
        return match[1] if match else None

    @property
    def data(self) -> dict[str, object]:
        """What its `change.yaml` says."""
        path = self.folder / "change.yaml"
        return read_yaml(path.read_text()) if path.is_file() else {}

    @property
    def status(self) -> object:
        """How far it got."""
        return self.data.get("status")

    @property
    def documents(self) -> list[str]:
        """What gets approved: the PRD, the design and the ADRs that are there."""
        found = [
            name for name in ("prd.md", "design.md") if (self.folder / name).is_file()
        ]
        return found + sorted(
            f"adrs/{path.name}" for path in (self.folder / "adrs").glob("*.md")
        )

    @property
    def approved(self) -> dict[str, object]:
        """The checksum of each document as it was approved."""
        return mapping(mapping(self.data.get("approved")).get("documents"))


def all_changes() -> list[Change]:
    """Every folder in `changes`, in order."""
    return [
        Change(folder)
        for folder in sorted((ROOT / "changes").iterdir())
        if folder.is_dir()
    ]
