"""Tests for the id that a device goes by."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.testing.codecs import stored, stored_and_read_back
from octopon.core.users.sub.device.device_id import DeviceId

_A_UUID = "11111111-1111-4111-8111-111111111111"


def test_it_is_stored_as_it_is() -> None:
    """Which for a browser is a UUID."""
    device_id = DeviceId(_A_UUID)

    assert stored(device_id) == str(device_id) == _A_UUID
    assert stored_and_read_back(device_id) == device_id


@pytest.mark.parametrize("raw", ["", "too-short", "a" * 65, "1111 1111 1111 1111"])
def test_it_has_to_look_like_one(raw: str) -> None:
    """Anything else did not come from the web UI."""
    with pytest.raises(InputValidationError):
        DeviceId(raw)
