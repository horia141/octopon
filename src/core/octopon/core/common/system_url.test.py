"""Tests for an address of a page of ours."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.common.system_url import SystemUrl
from octopon.core.testing.codecs import read, stored_and_read_back


@pytest.mark.parametrize(
    "raw",
    ["http://127.0.0.1:8107/app?invite=1", "https://app.example.com"],
)
def test_can_be_on_this_machine_or_elsewhere(raw: str) -> None:
    """With what comes after the path too."""
    url = read(SystemUrl, f" {raw} ")

    assert str(url) == raw
    assert stored_and_read_back(url) == url


@pytest.mark.parametrize(
    "raw", ["", "/app", "javascript:alert(1)", "http:///app", "http://[::1"]
)
def test_is_a_whole_address_of_a_page(raw: str) -> None:
    """Not a script, or a part of one."""
    with pytest.raises(InputValidationError, match="Invalid address"):
        read(SystemUrl, raw)
