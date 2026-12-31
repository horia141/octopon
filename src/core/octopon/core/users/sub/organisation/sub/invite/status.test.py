"""Tests for what became of an invite."""

import pytest
from octopon.core.testing.codecs import stored_and_read_back
from octopon.core.users.sub.organisation.sub.invite.status import InviteStatus


@pytest.mark.parametrize("status", list(InviteStatus))
def test_a_status_is_stored_and_read_back(status: InviteStatus) -> None:
    """As is."""
    assert stored_and_read_back(status) == status
