"""Find a file in a directory or the nearest of its parents that has it."""

from pathlib import Path


def find_up_the_dir_tree(start: Path, partial_path: str | Path) -> Path:
    """The file at `partial_path` in `start`, or in the nearest parent that has one.

    It does not matter which directory the program runs in.
    """
    start = start.absolute()
    for right_here in (start, *start.parents):
        config_file = right_here / partial_path
        if config_file.exists():
            return config_file
    raise Exception(f"Critical error - missing config file {partial_path}")
