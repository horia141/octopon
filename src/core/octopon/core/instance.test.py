"""Tests for instances."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.instance import (
    Instance,
    InstanceDatabaseDecoder,
    InstanceDatabaseEncoder,
)


def test_is_known_by_its_name() -> None:
    """As in `run:srv --instance my-branch`."""
    assert str(Instance("my-branch")) == "my-branch"


@pytest.mark.parametrize("name", ["", "TO-FILL", "-a", "a b", "a/b", "a\n"])
def test_refuses_what_is_not_a_name(name: str) -> None:
    """Among them what `Config.global` has, as nobody filled it in."""
    with pytest.raises(InputValidationError, match="An instance is named with"):
        Instance(name)


def test_is_kept_by_its_name() -> None:
    """And read back the same."""
    value = Instance("dev")
    kept = InstanceDatabaseEncoder().encode(value)
    assert kept == "dev"
    assert InstanceDatabaseDecoder().decode(kept) == value
