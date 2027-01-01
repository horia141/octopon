"""Tests for where a page of one of our sites is, within that site."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.common.url_path import UrlPath
from octopon.core.testing.codecs import read, stored_and_read_back


def test_is_from_the_root_of_a_site() -> None:
    """And kept as it is."""
    path = read(UrlPath, "/app/lifecycle/init/local/create-user")

    assert str(path) == "/app/lifecycle/init/local/create-user"
    assert stored_and_read_back(path) == path


@pytest.mark.parametrize(
    "raw",
    [
        "",
        "app/there",
        "//other.example.com/there",
        "https://other.example.com/",
        "/a b",
    ],
)
def test_anything_else_is_refused(raw: str) -> None:
    """A path is not empty, relative, the address of another site, or spaced."""
    with pytest.raises(InputValidationError):
        read(UrlPath, raw)
