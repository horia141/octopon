"""What the convention checks read of the repository."""

import subprocess
from pathlib import Path
from typing import Final

import yaml

ROOT: Final[Path] = Path(__file__).resolve().parents[4]


def repo_files(*pathspecs: str) -> list[str]:
    """The files that git knows or would add, relative to the root."""
    listed = subprocess.run(
        [
            "git",
            "ls-files",
            "--cached",
            "--others",
            "--exclude-standard",
            "--deduplicate",
            "--",
            *pathspecs,
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.splitlines()
    return sorted(path for path in listed if (ROOT / path).is_file())


def read_yaml(text: str) -> dict[str, object]:
    """A YAML mapping, with every value as it is written.

    YAML itself would take the key `on` for true, and the change `0002` for the number 2.
    """
    data = yaml.load(text, Loader=yaml.BaseLoader)
    if not isinstance(data, dict):
        raise ValueError("It has to have keys and values.")
    return data


def mapping(value: object) -> dict[str, object]:
    """A value that should be a mapping, or an empty one."""
    return value if isinstance(value, dict) else {}
