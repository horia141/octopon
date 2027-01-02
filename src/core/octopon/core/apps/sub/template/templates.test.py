"""Tests for all the templates, and what an app gets from one."""

import json
import tomllib
from pathlib import Path

import pytest
import yaml
from jupiter.framework.errors import InputValidationError
from jupiter.framework.utils.find_up_the_dir_tree import find_up_the_dir_tree
from octopon.core.apps.name import AppName
from octopon.core.apps.sub.template.name import AppTemplateName
from octopon.core.apps.sub.template.templates import AppTemplates

_NAME = AppTemplateName("one")
_ABOUT = """
name: one
title: The one
purpose: Everybody
contents: Everything
version: 1.2.3
"""


def _template(folder: Path, files: dict[str, str | bytes], about: str = _ABOUT) -> None:
    """Put a template in the folder."""
    (folder / "one" / "files").mkdir(parents=True)
    (folder / "one" / "template.yaml").write_text(about)
    for name, content in files.items():
        path = folder / "one" / "files" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode())


def _files(folder: Path, app_name: str = "My App") -> dict[str, bytes]:
    """What an app gets from it."""
    files = AppTemplates(folder).files_for(_NAME, AppName(app_name))
    return {str(it.path): it.content for it in files}


def test_ours_can_be_read() -> None:
    """And each says what it is for."""
    templates = AppTemplates(find_up_the_dir_tree(Path(__file__).parent, "templates"))

    assert [(str(it.name), it.title) for it in templates.all] == [
        ("python-cli", "Command line program"),
        ("docs-site", "Docs site"),
        ("empty", "Empty"),
        ("presentation-site", "Presentation site"),
        ("single-page-app", "Single page app"),
    ]
    assert all(it.purpose and it.contents for it in templates.all)
    for template in templates.all:
        files = templates.files_for(template.name, AppName("My App"))
        readme = next(it for it in files if str(it.path) == "README.md")
        assert readme.content.startswith(b"# My App\n")
        scripts = [it for it in files if it.path.name.endswith(".sh")]
        assert scripts
        assert all(it.is_executable for it in scripts)


def test_one_that_is_not_there_is_refused(tmp_path: Path) -> None:
    """Somebody made it up."""
    _template(tmp_path, {})
    templates = AppTemplates(tmp_path)

    assert templates.load(_NAME).title == "The one"
    with pytest.raises(InputValidationError, match="no template two"):
        templates.load(AppTemplateName("two"))


def test_the_names_are_filled_in(tmp_path: Path) -> None:
    """Also in those of files and folders. What else has braces is left alone."""
    _template(
        tmp_path,
        {
            "{{package}}/{{slug}}.py": '"{{name}}" {{package}} {{slug}}',
            "other": "{{ name }} {{other}} {name} {{name}",
            "logo.png": b"\x89 {{name}}",
        },
    )

    assert _files(tmp_path) == {
        "my_app/my-app.py": b'"My App" my_app my-app',
        "other": b"{{ name }} {{other}} {name} {{name}",
        "logo.png": b"\x89 {{name}}",
    }


@pytest.mark.parametrize(
    "app_name", ['Ada\'s "Big" App 🚀', "a\\", "{{slug}}", "bell\x07", "# no: 'yes'"]
)
def test_a_name_is_only_a_name_in_every_language(tmp_path: Path, app_name: str) -> None:
    """Whatever is in it."""
    line = 'name = "{{name}}"'
    _template(
        tmp_path,
        {
            "a.toml": line,
            "a.py": line,
            "a.json": '{"name": "{{name}}"}',
            "a.yaml": 'name: "{{name}}"',
        },
    )

    files = {name: text.decode() for name, text in _files(tmp_path, app_name).items()}

    assert tomllib.loads(files["a.toml"]) == {"name": app_name}
    assert json.loads(files["a.json"]) == {"name": app_name}
    assert yaml.safe_load(files["a.yaml"]) == {"name": app_name}
    values: dict[str, object] = {}
    exec(files["a.py"], values)
    assert values["name"] == app_name


def test_a_name_is_only_a_name_in_a_text(tmp_path: Path) -> None:
    """Most are left as they are, and the others are not read as Markdown."""
    _template(tmp_path, {"README.md": "# {{name}}"})

    assert _files(tmp_path, 'Ada\'s "Big" my_app')["README.md"] == (
        b'# Ada\'s "Big" my_app'
    )
    assert _files(tmp_path, "<b>*[x](y)*`\\")["README.md"] == (
        b"# \\<b\\>\\*\\[x\\](y)\\*\\`\\\\"
    )


@pytest.mark.parametrize(
    ("app_name", "written"),
    [
        ("C #", "C \\#"),
        ("C# & F#", "C# & F#"),
        ("# 1", "\\# 1"),
        ("__init__ _a", "\\_\\_init\\_\\_ \\_a"),
        ("A &amp; B & C; &#35;", "A \\&amp; B & C; \\&#35;"),
        ("https://a.com", "https\\://a.com"),
        ("www.a.com: me@a.com @ 5", "www\\.a.com: me\\@a.com @ 5"),
    ],
)
def test_only_what_would_mean_something_is_changed(
    tmp_path: Path, app_name: str, written: str
) -> None:
    """A name with a mark in it stays easy to read."""
    _template(tmp_path, {"README.md": "{{name}}"})

    assert _files(tmp_path, app_name)["README.md"].decode() == written


def test_a_name_is_one_line(tmp_path: Path) -> None:
    """More than one space shows as one everywhere, and a line can end something."""
    _template(tmp_path, {"README.md": "# {{name}}", "a.json": '"{{name}}"'})

    assert _files(tmp_path, " Two  spaces\n# and a line") == {
        "README.md": b"# Two spaces \\# and a line",
        "a.json": b'"Two spaces # and a line"',
    }


@pytest.mark.parametrize(
    ("app_name", "slug"),
    [
        ("Rich", "app-rich"),
        ("React", "app-react"),
        ("React dom", "app-react-dom"),
        ("Rich man", "rich-man"),
        ("Dom", "dom"),
    ],
)
def test_an_app_is_not_called_as_what_it_uses(
    tmp_path: Path, app_name: str, slug: str
) -> None:
    """A package cannot use one with its own name."""
    _template(
        tmp_path,
        {
            "uv.lock": '[[package]]\nname = "rich"\n\n[[package]]\nname = "{{slug}}"\n',
            "web/pnpm-lock.yaml": "packages:\n  react@19.2.0:\n  react-dom@19.2.0:\n",
            "{{slug}}": "",
        },
    )

    files = _files(tmp_path, app_name)

    assert slug in files
    assert f'name = "{slug}"'.encode() in files["uv.lock"]


def test_what_was_left_behind_is_not_for_an_app(tmp_path: Path) -> None:
    """Somebody may have looked at a folder, or run something in it."""
    _template(tmp_path, {"a.py": "", ".DS_Store": b"\0", "__pycache__/a.pyc": b"\0"})

    assert list(_files(tmp_path)) == ["a.py"]


@pytest.mark.parametrize(
    "about",
    [
        "",
        "[",
        _ABOUT.replace("title: The one", ""),
        _ABOUT.replace("1.2.3", "1.2"),
        _ABOUT.replace("name: one", "name: One"),
    ],
)
def test_a_mistake_in_one_is_found_at_the_start(tmp_path: Path, about: str) -> None:
    """And not when somebody picks it."""
    _template(tmp_path, {}, about)
    with pytest.raises(Exception, match="does not describe a template"):
        AppTemplates(tmp_path)


def test_one_is_named_like_its_folder(tmp_path: Path) -> None:
    """Or two could have the same name."""
    _template(tmp_path, {}, _ABOUT.replace("name: one", "name: two"))
    with pytest.raises(Exception, match="the name of its folder"):
        AppTemplates(tmp_path)


def test_there_has_to_be_one(tmp_path: Path) -> None:
    """It is the wrong folder otherwise."""
    with pytest.raises(Exception, match="no templates in"):
        AppTemplates(tmp_path)
