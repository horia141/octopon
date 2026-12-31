"""Tests for why something was archived."""

from octopon.core.archival_reason import OctoponArchivalReason
from octopon.core.testing.codecs import stored_and_read_back


def test_a_reason_is_stored_and_read_back() -> None:
    """As is."""
    assert (
        stored_and_read_back(OctoponArchivalReason.USER) == OctoponArchivalReason.USER
    )
