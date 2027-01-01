"""Tests for the name of an app."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.name import AppName
from octopon.core.testing.codecs import read, stored_and_read_back


def test_a_name_is_stored_and_read_back() -> None:
    """As long as it may be."""
    name = AppName("a" * 100)

    assert stored_and_read_back(name) == name


@pytest.mark.parametrize("raw", ["", "a" * 101])
def test_there_is_a_name_and_room_for_it(raw: str) -> None:
    """Otherwise it is refused."""
    with pytest.raises(InputValidationError):
        read(AppName, raw)
