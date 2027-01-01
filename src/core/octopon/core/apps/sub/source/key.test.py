"""Tests for the key that the source of an app is kept under."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.sub.source.key import AppSourceKey
from octopon.core.testing.codecs import stored_and_read_back


def test_each_new_one_is_another() -> None:
    """So no app gets the source of another one."""
    one = AppSourceKey.new_key()

    assert one != AppSourceKey.new_key()
    assert stored_and_read_back(one) == one


@pytest.mark.parametrize("raw", ["", "../other", "0b1f6c1e5d7c4f0fa0a35c5b8d1e2f30"])
def test_it_is_only_ever_written_in_one_way(raw: str) -> None:
    """It becomes the name of a folder."""
    with pytest.raises(InputValidationError):
        AppSourceKey(raw)
