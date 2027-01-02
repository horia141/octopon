"""Tests for something that only the use case of a run understands."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from jupiter.framework.run.payload import RunPayload
from jupiter.framework.testing.sample_run_world import (
    ReviewBookBrief,
    run_codecs,
)


def test_what_goes_in_comes_out() -> None:
    """Also after it was saved."""
    codecs = run_codecs()
    brief = ReviewBookBrief(book_ref_id=EntityId("7"), wish="be kind")

    saved = codecs.db_encode(RunPayload.pack(codecs, brief))

    assert saved == '{"book_ref_id": 7, "wish": "be kind", "called": null}'
    assert codecs.db_decode(RunPayload, saved).unpack(codecs, ReviewBookBrief) == brief


def test_it_has_to_be_json() -> None:
    """Nobody could get anything out of it."""
    with pytest.raises(InputValidationError, match="Expected JSON"):
        RunPayload("{")
