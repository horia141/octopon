"""Tests for the id of a change to the source of an app."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.sub.source.change_id import SourceChangeId
from octopon.core.testing.codecs import stored_and_read_back


def test_it_is_that_of_a_commit() -> None:
    """Which has forty digits."""
    change_id = SourceChangeId("0123456789abcdef" * 2 + "01234567")

    assert str(change_id) == "0123456789abcdef0123456789abcdef01234567"
    assert stored_and_read_back(change_id) == change_id


@pytest.mark.parametrize("raw", ["", "main", "HEAD~1", "0123456", "--all", "A" * 40])
def test_it_is_no_other_name_of_a_commit(raw: str) -> None:
    """Those can mean something else tomorrow, or something else to git."""
    with pytest.raises(InputValidationError):
        SourceChangeId(raw)
