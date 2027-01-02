"""Make an app from each template, as ThoughtForge does: make_apps.py <folder> [<template>].

Each goes in a folder of its own there, named after the template. It is a clone of the repository that
the app would have.
"""

import argparse
import asyncio
import subprocess
import tempfile
from pathlib import Path
from typing import Final

from jupiter.framework.base.timestamp import Timestamp
from octopon.core.apps.name import AppName
from octopon.core.apps.sub.source.impl.git import GitAppSource
from octopon.core.apps.sub.source.key import AppSourceKey
from octopon.core.apps.sub.template.name import AppTemplateName
from octopon.core.apps.sub.template.templates import AppTemplates

_TEMPLATES: Final[Path] = Path(__file__).resolve().parents[3] / "templates"


async def make_apps(folder: Path, only: str | None, name: str) -> None:
    """Make them, each with this name."""
    templates = AppTemplates(_TEMPLATES)
    wanted = [templates.load(AppTemplateName(only))] if only else templates.all
    with tempfile.TemporaryDirectory() as repositories:
        source = GitAppSource(Path(repositories), author="ThoughtForge")
        await source.prepare()
        for template in wanted:
            key = AppSourceKey.new_key()
            await source.create(
                key,
                templates.files_for(template.name, AppName(name)),
                message=f"Start from {template.title} {template.version}",
                created_at=Timestamp.from_unix_timestamp(0),
            )
            subprocess.run(
                [
                    *("git", "clone", "--quiet", "--no-hardlinks"),
                    *(f"{repositories}/{key}.git", str(folder / str(template.name))),
                ],
                check=True,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Make an app from each template")
    parser.add_argument("folder", type=Path)
    parser.add_argument("template", nargs="?", help="only from this one")
    parser.add_argument("--name", default="My app", help="what each app is called")
    args = parser.parse_args()
    asyncio.run(make_apps(args.folder, args.template or None, args.name))
