"""Tests for the name of an organisation."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.testing.codecs import read, stored_and_read_back
from octopon.core.users.sub.organisation.name import OrganisationName


def test_a_name_is_stored_and_read_back() -> None:
    """As is."""
    name = OrganisationName("Analytical Engines")

    assert str(name) == "Analytical Engines"
    assert stored_and_read_back(name) == name


def test_a_name_is_not_empty() -> None:
    """Spaces alone do not make one."""
    with pytest.raises(InputValidationError):
        read(OrganisationName, "   ")


def test_a_name_has_to_fit_where_it_is_kept() -> None:
    """In a hundred characters."""
    assert stored_and_read_back(OrganisationName("a" * 100)) == OrganisationName(
        "a" * 100
    )
    with pytest.raises(InputValidationError, match="at most 100 characters"):
        read(OrganisationName, "a" * 101)
