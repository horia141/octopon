"""Tests for the name of a user."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.testing.codecs import read, stored_and_read_back
from octopon.core.users.name import UserName


def test_a_name_is_stored_and_read_back() -> None:
    """As is."""
    name = UserName("Ada")

    assert str(name) == "Ada"
    assert stored_and_read_back(name) == name


def test_a_name_is_read_without_its_extra_spaces() -> None:
    """Around it and between its words."""
    assert read(UserName, "  Ada   too ") == UserName("Ada too")


def test_a_name_is_not_empty() -> None:
    """Spaces alone do not make one."""
    with pytest.raises(InputValidationError):
        read(UserName, "   ")


def test_a_name_has_to_fit_where_it_is_kept() -> None:
    """In a hundred characters."""
    assert stored_and_read_back(UserName("a" * 100)) == UserName("a" * 100)
    with pytest.raises(InputValidationError, match="at most 100 characters"):
        read(UserName, "a" * 101)
