"""All the templates, and what an app gets from one."""

import json
import re
from pathlib import Path
from typing import Final

import yaml
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.name import AppName
from octopon.core.apps.sub.source.new_file import NewSourceFile
from octopon.core.apps.sub.source.path import SourcePath
from octopon.core.apps.sub.template.name import AppTemplateName
from octopon.core.apps.sub.template.plain_name import PlainAppName
from octopon.core.apps.sub.template.template import AppTemplate
from octopon.core.apps.sub.template.version import AppTemplateVersion

# They name every package that an app uses.
_LOCK_FILES: Final[tuple[str, ...]] = ("uv.lock", "pnpm-lock.yaml")
# What macOS and Python leave behind in a folder.
_LEFT_BEHIND: Final[tuple[str, ...]] = (".DS_Store", "__pycache__")
# What means something in Markdown. Most names have none of it, and are easy to read there.
_MARKDOWN: Final[re.Pattern[str]] = re.compile(
    r"[\\`*\[\]<>]"
    # A heading, and the end of one.
    r"|(?<!\S)#"
    # Emphasis, but not what is within a word, as in `my_app`.
    r"|(?<![^\W_])_+|_+(?![^\W_])"
    # The name of a character, as in `&amp;`.
    r"|&(?=#?\w+;)"
    # Addresses, which would become links.
    r"|:(?=//)|(?<=\bwww)\.|(?<=\w)@(?=\w)"
)


class AppTemplates:
    """All the templates, and what an app gets from one.

    They come with ThoughtForge and do not change while it runs, so they are all read once.
    """

    _templates: Final[dict[AppTemplateName, AppTemplate]]
    _files: Final[dict[AppTemplateName, list[NewSourceFile]]]

    def __init__(self, folder: Path) -> None:
        """Read each template in the folder. One with a mistake in it stops us here."""
        self._templates = {}
        self._files = {}
        for source in sorted(folder.glob("*/template.yaml")):
            template = self._read(source)
            self._templates[template.name] = template
            self._files[template.name] = self._read_files(source.parent / "files")
        if not self._templates:
            raise Exception(f"There are no templates in {folder}")

    @property
    def all(self) -> list[AppTemplate]:
        """All of them, by title."""
        return sorted(self._templates.values(), key=lambda it: it.title)

    def load(self, name: AppTemplateName) -> AppTemplate:
        """One of them."""
        if name not in self._templates:
            raise InputValidationError(f"There is no template {name}")
        return self._templates[name]

    def files_for(
        self, name: AppTemplateName, app_name: AppName
    ) -> list[NewSourceFile]:
        """What an app with this name starts with, if it is made from this template."""
        files = self._files[self.load(name).name]
        locked = [
            file.content.decode() for file in files if file.path.name in _LOCK_FILES
        ]
        plain = PlainAppName.from_name(
            app_name,
            # Each name in there is between quotes, spaces and the like.
            lambda slug: any(
                re.search(rf"(?<![\w@/.-]){re.escape(slug)}(?![\w/.-])", one)
                for one in locked
            ),
        )
        values = {"slug": plain.slug, "package": plain.package}
        return [
            (
                NewSourceFile(
                    path=SourcePath(self._fill_in(str(file.path), values)),
                    content=self._fill_in(
                        file.content.decode(),
                        {**values, "name": self._written_in(file.path, app_name)},
                    ).encode(),
                    is_executable=file.is_executable,
                )
                if self._is_text(file.content)
                else file
            )
            for file in files
        ]

    @staticmethod
    def _read(source: Path) -> AppTemplate:
        try:
            about = yaml.safe_load(source.read_text())
            template = AppTemplate(
                name=AppTemplateName(about["name"]),
                version=AppTemplateVersion(about["version"]),
                title=str(about["title"]),
                purpose=str(about["purpose"]),
                contents=str(about["contents"]),
            )
        except (yaml.YAMLError, KeyError, TypeError, InputValidationError) as err:
            raise Exception(f"{source} does not describe a template: {err}") from err
        if str(template.name) != source.parent.name:
            raise Exception(f"{source} has to have the name of its folder")
        return template

    @staticmethod
    def _read_files(folder: Path) -> list[NewSourceFile]:
        return [
            NewSourceFile(
                path=SourcePath(path.relative_to(folder).as_posix()),
                content=path.read_bytes(),
                is_executable=bool(path.stat().st_mode & 0o100),
            )
            for path in sorted(folder.rglob("*"))
            if path.is_file() and not set(path.parts) & set(_LEFT_BEHIND)
        ]

    @staticmethod
    def _is_text(content: bytes) -> bool:
        try:
            content.decode()
        except UnicodeDecodeError:
            return False
        return True

    @staticmethod
    def _fill_in(text: str, values: dict[str, str]) -> str:
        """Fill them in all at once, as a name can have `{{slug}}` in it."""
        return re.sub(
            r"\{\{(\w+)\}\}", lambda it: values.get(it[1], it[0]), text, flags=re.ASCII
        )

    @staticmethod
    def _written_in(path: SourcePath, app_name: AppName) -> str:
        """A name so that it is only a name in a file, whatever is in it."""
        # Spaces in a row show as one, and a line that ends could be the end of more.
        name = " ".join(app_name.the_name.split())
        if path.name.endswith(".md"):
            return _MARKDOWN.sub(lambda it: re.sub(".", r"\\\g<0>", it[0]), name)
        # Everywhere else it is between double quotes, and every language that we have
        # templates for reads what JSON has there.
        return json.dumps(name, ensure_ascii=False)[1:-1]
