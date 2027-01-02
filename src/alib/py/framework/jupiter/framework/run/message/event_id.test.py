"""Tests for the place of an event in its run."""

import pytest
from hypothesis import given
from hypothesis import strategies as st
from jupiter.framework.errors import InputValidationError
from jupiter.framework.run.message.event_id import RunEventId
from jupiter.framework.testing.sample_run_world import run_codecs

_NUMBERS = st.integers(min_value=0, max_value=10**15 - 1)


@given(_NUMBERS, _NUMBERS)
def test_it_can_be_read_back(epoch: int, seq: int) -> None:
    """A browser gives it back as it got it."""
    event_id = RunEventId(epoch, seq)
    codecs = run_codecs()

    assert RunEventId.parse(str(event_id)) == event_id
    assert codecs.db_decode(RunEventId, codecs.db_encode(event_id)) == event_id


def test_a_later_worker_comes_after_all_of_an_earlier_one() -> None:
    """They are not sorted as text either."""
    ids = [RunEventId(2, 1), RunEventId(1, 10), RunEventId(1, 9)]

    assert [str(event_id) for event_id in sorted(ids)] == ["1-9", "1-10", "2-1"]


def test_it_has_no_place_among_other_things() -> None:
    """Comparing it with something else is a mistake."""
    with pytest.raises(TypeError):
        assert RunEventId(1, 1) < 5


@pytest.mark.parametrize("raw", ["", "1", "1-", "-1-1", "1-1-1", "a-b", "1-1\n"])
def test_something_else_is_refused(raw: str) -> None:
    """Anybody can send anything."""
    with pytest.raises(InputValidationError, match="Expected the id of an event"):
        RunEventId.parse(raw)
