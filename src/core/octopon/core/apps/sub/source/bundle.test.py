"""Tests for the source of an app as one file."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.apps.sub.source.bundle import (
    MAX_WORK_SIZE,
    SourceBundle,
    SourceBundleDatabaseDecoder,
    SourceBundleDatabaseEncoder,
)


def test_it_can_be_sent_as_letters() -> None:
    """Whatever is in it."""
    content = bytes(range(256))

    letters = SourceBundleDatabaseEncoder().encode(SourceBundle.from_bytes(content))

    assert isinstance(letters, str)
    assert SourceBundleDatabaseDecoder().decode(letters).to_bytes() == content


@pytest.mark.parametrize("letters", ["a", "ab!=", "é"])
def test_other_letters_are_refused(letters: str) -> None:
    """They come from a worker, so they can be anything."""
    with pytest.raises(InputValidationError, match="git bundle"):
        SourceBundle(letters)


def test_there_is_only_so_much_that_can_be_done_at_once() -> None:
    """Most likely it is videos or the like, which do not belong there."""
    assert SourceBundle.of_work(bytes(MAX_WORK_SIZE))
    with pytest.raises(InputValidationError, match="more than 20 MB"):
        SourceBundle.of_work(bytes(MAX_WORK_SIZE + 1))
