"""Tests for the source of apps in git repositories."""

import asyncio
import os
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest
from jupiter.framework.base.timestamp import Timestamp
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.sub.source.app_source import (
    SourceMovedError,
    SourceNotFoundError,
)
from octopon.core.apps.sub.source.branch import SourceBranch
from octopon.core.apps.sub.source.bundle import MAX_WORK_SIZE, SourceBundle
from octopon.core.apps.sub.source.change_id import SourceChangeId
from octopon.core.apps.sub.source.checkout import SourceCheckout
from octopon.core.apps.sub.source.content import SourceContent
from octopon.core.apps.sub.source.file_change import SourceFileChange
from octopon.core.apps.sub.source.file_diff import SourceFileDiff
from octopon.core.apps.sub.source.impl.git import GitAppSource
from octopon.core.apps.sub.source.key import AppSourceKey
from octopon.core.apps.sub.source.new_file import NewSourceFile
from octopon.core.apps.sub.source.path import SourcePath
from octopon.core.apps.sub.source.run_git import run_git

_KEY = AppSourceKey.new_key()
_NOW = Timestamp.from_unix_timestamp(1_700_000_000)


@pytest.fixture()
async def source(tmp_path: Path) -> GitAppSource:
    """One in a folder that is not there yet."""
    source = GitAppSource(tmp_path / "some" / "apps", author="ThoughtForge")
    await source.prepare()
    return source


@pytest.fixture()
def folder(tmp_path: Path) -> Path:
    """Where it keeps the repositories."""
    return tmp_path / "some" / "apps"


@pytest.fixture()
def commit(folder: Path) -> Callable[..., str]:
    """Makes another commit, from what `git fast-import` takes, as agents do later."""

    def make(*files: str, more: str = "", branch: str = "main", at: int = 60) -> str:
        repository = f"--git-dir={folder / f'{_KEY}.git'}"
        message = "Change it\n\nAs somebody\nasked.\n"
        start = (
            f"commit refs/heads/{branch}\n"
            f"committer Ada <a@example.com> {1_700_000_000 + at} +0200\n"
            f"data {len(message)}\n{message}{more}"
        )
        subprocess.run(
            ["git", repository, "fast-import", "--quiet", "--force"],
            input=(start + "".join(files)).encode("latin-1"),
            check=True,
        )
        return subprocess.run(
            ["git", repository, "rev-parse", f"refs/heads/{branch}"],
            stdout=subprocess.PIPE,
            check=True,
            text=True,
        ).stdout.strip()

    return make


def _put(path: str, text: str, mode: str = "100644") -> str:
    return f"M {mode} inline {path}\ndata {len(text)}\n{text}\n"


def _after(folder: Path) -> str:
    """Makes a commit one that comes after what is there."""
    head = (folder / f"{_KEY}.git" / "refs" / "heads" / "main").read_text()
    return f"from {head}"


async def _create(source: GitAppSource, **files: str | bytes) -> None:
    """Make the source of the app. An underscore is a dot in the name."""
    await source.create(
        _KEY,
        [
            NewSourceFile(
                SourcePath(name.replace("_", ".")),
                text if isinstance(text, bytes) else text.encode(),
            )
            for name, text in files.items()
        ],
        message="Start from a template",
        created_at=_NOW,
    )


async def test_what_is_put_in_can_be_read(source: GitAppSource) -> None:
    """Whatever the names and what is in them, and with folders before files."""
    awkward = 'sub/a "quoted" \\ name\nof two lines ü.txt'
    await source.create(
        _KEY,
        [
            NewSourceFile(SourcePath("README.md"), b"# Hi\n"),
            NewSourceFile(SourcePath("run.sh"), b"ls\n", is_executable=True),
            NewSourceFile(SourcePath(awkward), "done\nM 1 ü\n".encode()),
            NewSourceFile(SourcePath("sub/deep/logo.png"), b"\x89\0\n"),
            NewSourceFile(SourcePath("--help"), b""),
        ],
        message="Start",
        created_at=_NOW,
    )

    top = await source.list_folder(_KEY, SourcePath.top())
    sub = await source.list_folder(_KEY, SourcePath("sub"))

    assert [(str(it.path), it.is_folder, it.size) for it in top] == [
        ("sub", True, None),
        ("--help", False, 0),
        ("README.md", False, 5),
        ("run.sh", False, 3),
    ]
    assert [(str(it.path), it.is_folder, it.size) for it in sub] == [
        ("sub/deep", True, None),
        (awkward, False, 12),
    ]
    assert (await source.read_file(_KEY, SourcePath("README.md"))).text == "# Hi\n"
    assert (await source.read_file(_KEY, SourcePath(awkward))).text == "done\nM 1 ü\n"
    assert (await source.read_file(_KEY, SourcePath("--help"))).text == ""
    logo = await source.read_file(_KEY, SourcePath("sub/deep/logo.png"))
    assert (logo.content, logo.size) == (SourceContent.NOT_TEXT, 3)


async def test_the_first_change_is_by_us(source: GitAppSource, folder: Path) -> None:
    """With nobody's address in it, and in a repository that git finds nothing wrong with."""
    await _create(source, a_txt="a\n")

    [change] = await source.find_changes(_KEY, limit=10)

    assert (change.author, change.made_at) == ("ThoughtForge", _NOW)
    assert (change.title, change.text) == ("Start from a template", "")
    repository = f"--git-dir={folder / f'{_KEY}.git'}"
    raw = subprocess.check_output(["git", repository, "cat-file", "-p", "main"])
    assert b"committer ThoughtForge <> 1700000000 +0000" in raw
    subprocess.run(["git", repository, "fsck", "--strict"], check=True)


async def test_a_program_stays_one(source: GitAppSource, folder: Path) -> None:
    """Or an app could not run its own scripts."""
    script = NewSourceFile(SourcePath("run.sh"), b"ls\n", is_executable=True)
    await source.create(_KEY, [script], message="Start", created_at=_NOW)

    repository = f"--git-dir={folder / f'{_KEY}.git'}"
    listed = subprocess.check_output(["git", repository, "ls-tree", "main"])

    assert listed.startswith(b"100755 blob")


async def test_an_app_can_start_with_nothing(source: GitAppSource) -> None:
    """Then its top folder is empty, and not missing."""
    await _create(source)

    assert await source.list_folder(_KEY, SourcePath.top()) == []


async def test_it_is_there_once_it_is_made(source: GitAppSource) -> None:
    """And not after it is removed."""
    assert not await source.exists(_KEY)
    await _create(source, a_txt="A")
    assert await source.exists(_KEY)
    await source.remove(_KEY)
    assert not await source.exists(_KEY)


async def test_making_it_again_changes_nothing(source: GitAppSource) -> None:
    """So anybody can try again."""
    await _create(source, a_txt="a")
    await _create(source, b_txt="b")

    [entry] = await source.list_folder(_KEY, SourcePath.top())

    assert str(entry.path) == "a.txt"
    assert len(await source.find_changes(_KEY, limit=10)) == 1


async def test_it_is_made_once_by_many_at_the_same_time(
    source: GitAppSource, folder: Path
) -> None:
    """The user can try again just when the job does."""
    await asyncio.gather(*(_create(source, a_txt="a") for _ in range(5)))

    assert len(await source.find_changes(_KEY, limit=10)) == 1
    assert [it.name for it in folder.iterdir()] == [f"{_KEY}.git"]


async def test_what_was_never_finished_is_not_there(
    source: GitAppSource, folder: Path
) -> None:
    """Only the next try cleans it up, or whoever removes it."""
    unfinished = folder / f"{_KEY}.new-0123abc"
    unfinished.mkdir()

    with pytest.raises(SourceNotFoundError):
        await source.list_folder(_KEY, SourcePath.top())
    assert await source.find_all() == [_KEY]

    await _create(source, a_txt="a")
    assert not unfinished.exists()

    unfinished.mkdir()
    await source.remove(_KEY)
    assert await source.find_all() == []


async def test_it_says_what_went_wrong_when_it_cannot_make_one(
    folder: Path,
) -> None:
    """And there is nothing then, so that it can be tried again."""
    source = GitAppSource(folder, author="ThoughtForge\nand more")
    await source.prepare()

    with pytest.raises(Exception, match="git failed: fatal: "):
        await _create(source)

    assert not (folder / f"{_KEY}.git").exists()


async def test_removing_it_leaves_the_others(source: GitAppSource) -> None:
    """Removing it again is no problem."""
    other = AppSourceKey.new_key()
    await _create(source, a_txt="a")
    await source.create(other, [], message="Start", created_at=_NOW)
    assert await source.find_all() == sorted([_KEY, other], key=str)

    await source.remove(_KEY)
    await source.remove(_KEY)

    assert await source.find_all() == [other]


async def test_what_is_not_ours_in_the_folder_is_left_out(
    source: GitAppSource, folder: Path
) -> None:
    """So nobody deletes it either."""
    (folder / ".DS_Store").touch()
    (folder / "notes.git").mkdir()

    assert await source.find_all() == []


async def test_what_is_not_there_is_not_found(source: GitAppSource) -> None:
    """A folder is no file, and a file no folder. A name is never a pattern."""
    await source.create(
        _KEY,
        [NewSourceFile(SourcePath("sub/a.txt"), b"a")],
        message="Start",
        created_at=_NOW,
    )

    for path in ("", "nope", "sub", "sub/*", ":(top)sub/a.txt"):
        with pytest.raises(SourceNotFoundError):
            await source.read_file(_KEY, SourcePath(path))
    for path in ("nope", "sub/a.txt", "s*"):
        with pytest.raises(SourceNotFoundError):
            await source.list_folder(_KEY, SourcePath(path))
    with pytest.raises(SourceNotFoundError):
        await source.find_changes(AppSourceKey.new_key(), limit=10)


async def test_a_long_file_is_not_read(source: GitAppSource) -> None:
    """It only says how long it is."""
    await _create(source, long_txt="a" * (512 * 1024 + 1), fits_txt="a" * 512 * 1024)

    long = await source.read_file(_KEY, SourcePath("long.txt"))
    fits = await source.read_file(_KEY, SourcePath("fits.txt"))

    assert (long.content, long.size) == (SourceContent.TOO_LONG, 512 * 1024 + 1)
    assert fits.content == SourceContent.TEXT


async def test_a_link_shows_where_it_goes(
    source: GitAppSource, folder: Path, commit: Callable[..., str]
) -> None:
    """And never what is there, which could be anything on this machine. Another repository
    in there is left out, as it is not in this one.
    """
    await _create(source, a_txt="a")
    commit(
        _put("link", "/etc/passwd", "120000"),
        f"M 160000 {'1' * 40} other\n",
        more=_after(folder),
    )

    entries = await source.list_folder(_KEY, SourcePath.top())

    assert [str(it.path) for it in entries] == ["a.txt", "link"]
    link = await source.read_file(_KEY, SourcePath("link"))
    assert link.text == "/etc/passwd"
    with pytest.raises(SourceNotFoundError):
        await source.read_file(_KEY, SourcePath("other"))


async def test_the_newest_change_is_first(
    source: GitAppSource, folder: Path, commit: Callable[..., str]
) -> None:
    """With who made it, when, and why."""
    await _create(source, a_txt="a")
    second = commit(_put("b", "b"), more=_after(folder))
    third = commit(_put("c", "c"), more=_after(folder), at=120)

    changes = await source.find_changes(_KEY, limit=2)

    assert [str(it.id) for it in changes] == [third, second]
    assert (changes[1].author, changes[1].title) == ("Ada", "Change it")
    assert changes[1].text == "As somebody\nasked."
    assert changes[1].made_at == Timestamp.from_unix_timestamp(1_700_000_060)


async def test_the_first_change_adds_everything(source: GitAppSource) -> None:
    """It is compared with nothing."""
    await _create(source, a_txt="a\nb\n")
    [change] = await source.find_changes(_KEY, limit=1)

    diff = await source.load_change(_KEY, change.id)

    assert diff.change == change
    [file] = diff.files
    assert (str(file.path), file.change) == ("a.txt", SourceFileChange.ADDED)
    assert file.lines == "@@ -0,0 +1,2 @@\n+a\n+b"


async def test_a_change_says_what_it_did_to_each_file(
    source: GitAppSource, folder: Path, commit: Callable[..., str]
) -> None:
    """Also when a file looks like what git says itself, or its name is an awkward one."""
    moved = "".join(f"line {it}\n" for it in range(20))
    await _create(
        source,
        changed_txt="one\ndiff --git a/x b/x\n@@ three\n",
        gone_txt="bye",
        image_png=b"\0",
        kind_txt="text\n",
        old_txt=moved,
    )
    change_id = commit(
        _put("changed.txt", "two\ndiff --git a/x b/x\n@@ three\n"),
        _put("image.png", "\0\0"),
        _put("kind.txt", "a.txt", "120000"),
        "D gone.txt\n",
        'R old.txt "new\\n\\"name\\""\n',
        _put("run.sh", "", "100755"),
        more=_after(folder),
    )

    diff = await source.load_change(_KEY, SourceChangeId(change_id))

    text, not_text = SourceContent.TEXT, SourceContent.NOT_TEXT
    assert {str(it.path): (it.change, it.content, it.lines) for it in diff.files} == {
        "changed.txt": (
            SourceFileChange.CHANGED,
            text,
            "@@ -1,3 +1,3 @@\n-one\n+two\n diff --git a/x b/x\n @@ three",
        ),
        "gone.txt": (
            SourceFileChange.REMOVED,
            text,
            "@@ -1 +0,0 @@\n-bye\n\\ No newline at end of file",
        ),
        "image.png": (SourceFileChange.CHANGED, not_text, ""),
        "kind.txt": (
            SourceFileChange.CHANGED,
            text,
            "@@ -1 +0,0 @@\n-text\n"
            "@@ -0,0 +1 @@\n+a.txt\n\\ No newline at end of file",
        ),
        'new\n"name"': (SourceFileChange.MOVED, text, ""),
        "run.sh": (SourceFileChange.ADDED, text, ""),
    }
    assert {str(it.path): str(it.old_path) for it in diff.files if it.old_path} == {
        'new\n"name"': "old.txt"
    }


async def test_a_merge_says_what_it_brought(
    source: GitAppSource, folder: Path, commit: Callable[..., str]
) -> None:
    """Which is how it differs from what it was merged into."""
    await _create(source, a_txt="a")
    start = _after(folder)
    commit(_put("side.txt", "s"), more=start, branch="side")
    merge = commit(
        _put("side.txt", "s"),
        more=start + "merge refs/heads/side^0\n",
        at=120,
    )

    diff = await source.load_change(_KEY, SourceChangeId(merge))

    assert [str(it.path) for it in diff.files] == ["side.txt"]


async def test_what_is_too_long_in_a_change_is_left_out(
    source: GitAppSource, folder: Path, commit: Callable[..., str]
) -> None:
    """And once it is too long altogether, so is everything after that."""
    await _create(source, a_txt="a")
    line = "x" * 99 + "\n"
    change_id = commit(
        _put("a_long.txt", line * 6000),
        _put("b_short.txt", "b"),
        *(_put(f"c{it}.txt", line * 5000) for it in range(4)),
        _put("d_short.txt", "d"),
        more=_after(folder),
    )

    diff = await source.load_change(_KEY, SourceChangeId(change_id))

    assert {str(it.path): it.content.value for it in diff.files} == {
        "a_long.txt": "too-long",
        "b_short.txt": "text",
        "c0.txt": "text",
        "c1.txt": "text",
        "c2.txt": "too-long",
        "c3.txt": "too-long",
        "d_short.txt": "too-long",
    }


async def test_only_a_change_is_a_change(source: GitAppSource, folder: Path) -> None:
    """The id of a file is none, and neither is one that nobody has."""
    await _create(source, a_txt="a")
    repository = f"--git-dir={folder / f'{_KEY}.git'}"
    blob = subprocess.check_output(
        ["git", repository, "rev-parse", "main:a.txt"], text=True
    )

    for id_ in (blob.strip(), "0" * 40):
        with pytest.raises(SourceNotFoundError):
            await source.load_change(_KEY, SourceChangeId(id_))


async def test_the_settings_of_who_runs_us_do_not_matter(
    source: GitAppSource, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Theirs could change what git says, and run programs."""
    settings = tmp_path / "gitconfig"
    settings.write_text("[log]\n\tshowSignature = true\n[init]\n\tnope")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(settings))
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "other"))
    monkeypatch.setenv("GIT_EXTERNAL_DIFF", "false")
    monkeypatch.setenv("HOME", str(tmp_path))

    await _create(source, a_txt="a")
    [change] = await source.find_changes(_KEY, limit=1)

    assert len((await source.load_change(_KEY, change.id)).files) == 1


@pytest.mark.parametrize(
    ("script", "wrong"),
    [
        (None, "install it"),
        ("echo git version 2.31.9", "needs git 2.32, and this is git version 2.31.9"),
        ("echo something else", "and this is something else"),
    ],
)
async def test_it_needs_a_git_that_can_do_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, script: str | None, wrong: str
) -> None:
    """The server says so when it starts, and not when somebody makes an app."""
    _fake_git(tmp_path, monkeypatch, script)
    with pytest.raises(Exception, match=wrong):
        await GitAppSource(tmp_path / "apps", author="Us").prepare()


def _fake_git(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, script: str | None
) -> None:
    """Have another git, or none."""
    programs = tmp_path / "bin"
    programs.mkdir()
    if script is not None:
        (programs / "git").write_text(f"#!/bin/sh\n{script}\n")
        (programs / "git").chmod(0o755)
    monkeypatch.setenv("PATH", str(programs))


_BRANCH = SourceBranch("quick-edit-1")
_LATER = Timestamp.from_unix_timestamp(1_700_000_500)


async def _work(
    source: GitAppSource, folder: Path, **files: str | None
) -> SourceBundle:
    """What somebody gives back who changed these files, or deleted them."""
    folder.mkdir()
    checkout = await SourceCheckout.make(
        folder, await source.pack(_KEY, _BRANCH), _BRANCH
    )
    for name, text in files.items():
        path = folder / name.replace("_", ".")
        if text is None:
            path.unlink(missing_ok=True)
        else:
            path.write_text(text)
    return await checkout.pack_work()


def _evil(folder: Path, commands: str, tmp_path: Path) -> SourceBundle:
    """What somebody gives back who knows their way around git."""
    there = tmp_path / "evil"
    subprocess.run(
        ["git", "clone", "--quiet", str(folder / f"{_KEY}.git"), str(there)], check=True
    )
    script = (
        "set -e\nexport GIT_COMMITTER_NAME=E GIT_COMMITTER_EMAIL=e GIT_AUTHOR_NAME=E "
        f"GIT_AUTHOR_EMAIL=e\n{commands}\n"
    )
    subprocess.run(["sh", "-c", script], cwd=there, check=True)
    return SourceBundle.from_bytes((there / "b").read_bytes())


async def _accept(source: GitAppSource, onto: SourceChangeId) -> SourceChangeId:
    return await source.accept(
        *(_KEY, _BRANCH),
        onto=onto,
        author="Ada Lovelace",
        message="Make it blue\n\nAn agent made this.",
        made_at=_LATER,
    )


async def test_work_is_not_in_the_app_before_it_is_accepted(
    source: GitAppSource, tmp_path: Path
) -> None:
    """Then all of it is one change, by who asked for it."""
    await _create(source, a_txt="a", b_txt="b")
    [first] = await source.find_changes(_KEY, limit=5)

    for step in ("1", "2"):
        work = await _work(source, tmp_path / step, a_txt=step, b_txt=None)
        assert await source.take_over(_KEY, _BRANCH, work)

    assert await source.find_changes(_KEY, limit=5) == [first]
    assert (await source.read_file(_KEY, SourcePath("a.txt"))).text == "a"
    different = await source.compare(_KEY, _BRANCH)
    assert [(str(it.path), it.change, it.lines) for it in different] == [
        (
            "a.txt",
            SourceFileChange.CHANGED,
            "@@ -1 +1 @@\n-a\n\\ No newline at end of file\n+2\n\\ No newline at end of file",
        ),
        (
            "b.txt",
            SourceFileChange.REMOVED,
            "@@ -1 +0,0 @@\n-b\n\\ No newline at end of file",
        ),
    ]

    change_id = await _accept(source, first.id)

    [change, before] = await source.find_changes(_KEY, limit=5)
    assert (change.id, before) == (change_id, first)
    assert (change.author, change.made_at) == ("Ada Lovelace", _LATER)
    assert (change.title, change.text) == ("Make it blue", "An agent made this.")
    assert [
        str(it.path) for it in await source.list_folder(_KEY, SourcePath.top())
    ] == ["a.txt"]
    assert await source.compare(_KEY, _BRANCH) == []


async def test_work_goes_on_from_what_is_there(
    source: GitAppSource, tmp_path: Path
) -> None:
    """Whoever takes over has the files as the one before left them."""
    await _create(source, a_txt="a")
    await source.take_over(
        _KEY, _BRANCH, await _work(source, tmp_path / "1", b_txt="b")
    )

    await source.take_over(
        _KEY, _BRANCH, await _work(source, tmp_path / "2", c_txt="c")
    )

    assert [str(it.path) for it in await source.compare(_KEY, _BRANCH)] == [
        "b.txt",
        "c.txt",
    ]


async def test_a_branch_can_go_while_it_is_compared(
    source: GitAppSource, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """As when somebody discards what another one looks at."""
    await _create(source, a_txt="a")
    await source.take_over(
        _KEY, _BRANCH, await _work(source, tmp_path / "1", b_txt="b")
    )
    diff = source._diff

    async def too_late(key: AppSourceKey, *what: str) -> list[SourceFileDiff]:
        await source.remove_branch(key, _BRANCH)
        return await diff(key, *what)

    monkeypatch.setattr(source, "_diff", too_late)

    assert [str(it.path) for it in await source.compare(_KEY, _BRANCH)] == ["b.txt"]
    assert await source.compare(_KEY, _BRANCH) == []


async def test_work_that_changes_nothing_says_so(
    source: GitAppSource, tmp_path: Path
) -> None:
    """Also if it did at first. Taking over the same twice changes nothing."""
    await _create(source, a_txt="a")
    work = await _work(source, tmp_path / "1", a_txt="b")
    assert await source.take_over(_KEY, _BRANCH, work)
    assert await source.take_over(_KEY, _BRANCH, work)

    work = await _work(source, tmp_path / "2", a_txt="a")
    assert not await source.take_over(_KEY, _BRANCH, work)
    assert await source.compare(_KEY, _BRANCH) == []


async def test_nothing_else_that_comes_with_work_gets_in(
    source: GitAppSource, folder: Path, tmp_path: Path
) -> None:
    """Such as another branch, or one that is there already."""
    await _create(source, a_txt="a")
    bundle = _evil(
        folder,
        "echo evil >a.txt; git commit -qam Evil; git update-ref refs/work HEAD\n"
        "git update-ref refs/heads/quick-edit-2 HEAD; git tag v1\n"
        "git bundle create -q b refs/work main quick-edit-2 v1",
        tmp_path,
    )

    assert await source.take_over(_KEY, _BRANCH, bundle)

    refs = subprocess.run(
        [
            "git",
            f"--git-dir={folder / f'{_KEY}.git'}",
            "for-each-ref",
            "--format=%(refname)",
        ],
        stdout=subprocess.PIPE,
        check=True,
        text=True,
    ).stdout.split()
    assert refs == ["refs/heads/main", "refs/heads/quick-edit-1"]
    assert (await source.read_file(_KEY, SourcePath("a.txt"))).text == "a"


@pytest.mark.parametrize(
    "commands",
    [
        # A folder that git would take settings and hooks from.
        "blob=$(echo evil | git hash-object -w --stdin)\n"
        'sub=$(printf "100644 blob $blob\\tconfig\\n" | git mktree)\n'
        'tree=$(printf "040000 tree $sub\\t.git\\n" | git mktree)\n'
        "git update-ref refs/work $(git commit-tree -m Evil $tree)\n"
        "git bundle create -q b refs/work",
        # Work under another name.
        "git bundle create -q b main",
        # Something that is not a bundle.
        "echo evil >b",
    ],
)
async def test_work_that_is_not_right_is_refused(
    source: GitAppSource, folder: Path, tmp_path: Path, commands: str
) -> None:
    """Nothing is different then."""
    await _create(source, a_txt="a")
    with pytest.raises(Exception, match="git failed"):
        await source.take_over(_KEY, _BRANCH, _evil(folder, commands, tmp_path))

    assert await source.compare(_KEY, _BRANCH) == []


async def test_too_much_work_is_refused(source: GitAppSource) -> None:
    """Whoever sent it should have said so, and did not."""
    await _create(source, a_txt="a")
    with pytest.raises(InputValidationError, match="more than 20 MB"):
        await source.take_over(
            _KEY, _BRANCH, SourceBundle.from_bytes(bytes(MAX_WORK_SIZE + 1))
        )


async def test_accepting_twice_makes_one_change(
    source: GitAppSource, tmp_path: Path
) -> None:
    """We can stop right after the first time, before anybody knows of it."""
    await _create(source, a_txt="a")
    [first] = await source.find_changes(_KEY, limit=5)
    await source.take_over(
        _KEY, _BRANCH, await _work(source, tmp_path / "1", a_txt="b")
    )

    assert await _accept(source, first.id) == await _accept(source, first.id)

    assert len(await source.find_changes(_KEY, limit=5)) == 2


async def test_work_on_an_app_that_is_another_one_now_is_not_accepted(
    source: GitAppSource, tmp_path: Path, commit: Callable[..., str]
) -> None:
    """It would undo what somebody did meanwhile."""
    await _create(source, a_txt="a")
    [first] = await source.find_changes(_KEY, limit=5)
    await source.take_over(
        _KEY, _BRANCH, await _work(source, tmp_path / "1", a_txt="b")
    )
    for text in ("c", "d"):
        commit(_put("a.txt", text), more="from refs/heads/main^0\n")
        with pytest.raises(SourceMovedError):
            await _accept(source, first.id)

    assert (await source.read_file(_KEY, SourcePath("a.txt"))).text == "d"


@pytest.mark.parametrize(
    ("name", "author"),
    [
        ("Ada <ada@example.com>", "Ada ada@example.com"),
        ("Ada\ncommitter Eve", "Ada committer Eve"),
        ("<>", "Somebody"),
    ],
)
async def test_a_name_cannot_say_more_than_that(
    source: GitAppSource, tmp_path: Path, name: str, author: str
) -> None:
    """People can call themselves what they like."""
    await _create(source, a_txt="a")
    [first] = await source.find_changes(_KEY, limit=5)
    await source.take_over(
        _KEY, _BRANCH, await _work(source, tmp_path / "1", a_txt="b")
    )

    await source.accept(
        *(_KEY, _BRANCH), onto=first.id, author=name, message="Do it", made_at=_LATER
    )

    [change, _] = await source.find_changes(_KEY, limit=5)
    assert (change.author, change.title) == (author, "Do it")


async def test_a_branch_can_be_deleted(source: GitAppSource, tmp_path: Path) -> None:
    """Also if it is gone already."""
    await _create(source, a_txt="a")
    await source.take_over(
        _KEY, _BRANCH, await _work(source, tmp_path / "1", a_txt="b")
    )

    for _ in range(2):
        await source.remove_branch(_KEY, _BRANCH)
        assert await source.compare(_KEY, _BRANCH) == []


async def test_tidying_leaves_what_is_on_a_branch(
    source: GitAppSource, folder: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """That is the app, and what somebody still works on."""
    await _create(source, a_txt="a")
    other = SourceBranch("quick-edit-2")
    gone = await _work(source, tmp_path / "1", a_txt="gone")
    await source.take_over(_KEY, _BRANCH, gone)
    await source.take_over(
        _KEY, other, await _work(source, tmp_path / "2", a_txt="here")
    )
    assert await source.find_branches(_KEY) == [_BRANCH, other]
    await source.remove_branch(_KEY, _BRANCH)
    # It only deletes what has been there for a while, so that is how it has to look.
    for one in (folder / f"{_KEY}.git" / "objects").rglob("*"):
        os.utime(one, (0, 0))

    await source.tidy(_KEY)

    assert await source.find_branches(_KEY) == [other]
    assert len(await source.compare(_KEY, other)) == 1
    assert (await source.read_file(_KEY, SourcePath("a.txt"))).text == "a"
    for text, is_there in (("gone", False), ("here", True)):
        blob = await run_git("hash-object", "--stdin", stdin=text.encode())
        found = subprocess.run(
            [
                "git",
                f"--git-dir={folder / f'{_KEY}.git'}",
                "cat-file",
                "-e",
                blob.strip(),
            ],
            check=False,
        )
        assert (found.returncode == 0) == is_there
