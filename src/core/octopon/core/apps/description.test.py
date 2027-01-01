"""Tests for the description of an app."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.description import AppDescription
from octopon.core.testing.codecs import read, stored_and_read_back


def test_a_description_is_stored_and_read_back() -> None:
    """On all of its lines."""
    description = AppDescription("What to buy.\nAnd where.")

    assert str(description) == "What to buy.\nAnd where."
    assert stored_and_read_back(description) == description


@pytest.mark.parametrize("raw", ["", "  \n ", "a" * 2001])
def test_a_description_says_something_and_not_too_much(raw: str) -> None:
    """Or there is none."""
    with pytest.raises(InputValidationError):
        read(AppDescription, raw)
