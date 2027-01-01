"""Tests for the name of a device."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.users.sub.device.name import DeviceName


def test_it_has_up_to_100_characters() -> None:
    """There is no room for more."""
    assert str(DeviceName("a" * 100)) == "a" * 100
    with pytest.raises(InputValidationError, match="at most 100 characters"):
        DeviceName("a" * 101)
