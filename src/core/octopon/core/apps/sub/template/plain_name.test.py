"""Tests for the name of an app for where only a plain one will do."""

import pytest
from octopon.core.apps.name import AppName
from octopon.core.apps.sub.template.plain_name import PlainAppName


@pytest.mark.parametrize(
    ("name", "slug"),
    [
        ("My Tool", "my-tool"),
        ('Ada\'s "Big" App 🚀', "ada-s-big-app"),
        ("Café Nr. 5!", "cafe-nr-5"),
        ("Größe", "grosse"),
        ("--rm -rf /", "rm-rf"),
        ("../../etc", "etc"),
        ("ﬁle", "file"),
    ],
)
def test_it_is_what_is_left_of_the_name(name: str, slug: str) -> None:
    """Letters without what is on top of them, and a dash for the rest."""
    plain = PlainAppName.from_name(AppName(name))

    assert plain.slug == slug
    assert plain.package == slug.replace("-", "_")
    assert plain.package.isidentifier()


@pytest.mark.parametrize("name", ["世界", "🚀", "!"])
def test_a_name_without_such_letters_gets_one(name: str) -> None:
    """There has to be something."""
    assert PlainAppName.from_name(AppName(name)).slug == "app"


@pytest.mark.parametrize("name", ["2048", "json", "Class", "Test", "Taken"])
def test_it_is_not_one_that_means_something_already(name: str) -> None:
    """A number is no name for a package, and Python would find its own `json` first."""
    plain = PlainAppName.from_name(AppName(name), lambda slug: slug == "taken")

    assert plain.slug == f"app-{name.lower()}"


@pytest.mark.parametrize("name", ["a" * 100, "a" * 39 + " bcd", "1" * 100])
def test_it_is_never_long(name: str) -> None:
    """And does not end with a dash where it is cut."""
    plain = PlainAppName.from_name(AppName(name))

    assert 39 <= len(plain.slug) <= 40
    assert not plain.slug.endswith("-")
