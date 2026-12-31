"""Tests for universes."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.universe import (
    Universe,
    UniverseDatabaseDecoder,
    UniverseDatabaseEncoder,
)


@pytest.mark.parametrize(
    "name", ["dev", "thoughtforge", "thoughtforge.my-company.example"]
)
def test_is_known_by_its_name(name: str) -> None:
    """Ours have a word, and those of others a domain."""
    assert str(Universe(name)) == name


@pytest.mark.parametrize("name", ["", "Dev", "a b", "-dev", "a..b", "dev\n", "a/b"])
def test_refuses_what_cannot_be_in_a_domain(name: str) -> None:
    """It becomes a part of other names."""
    with pytest.raises(InputValidationError, match="A universe is named with"):
        Universe(name)


def test_is_kept_by_its_name() -> None:
    """And read back the same."""
    value = Universe("dev")
    kept = UniverseDatabaseEncoder().encode(value)
    assert kept == "dev"
    assert UniverseDatabaseDecoder().decode(kept) == value
