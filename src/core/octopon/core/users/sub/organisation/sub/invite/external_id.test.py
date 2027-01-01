"""Tests for the id that the link of an invite has."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.testing.codecs import read, stored_and_read_back
from octopon.core.users.sub.organisation.sub.invite.external_id import InviteExternalId


def test_each_new_one_is_another() -> None:
    """So nobody can guess one from the one that they got."""
    one = InviteExternalId.new_external_id()

    assert one != InviteExternalId.new_external_id()
    assert stored_and_read_back(one) == one


def test_it_is_read_from_a_link_in_capitals_too() -> None:
    """Some programs change that."""
    one = InviteExternalId.new_external_id()

    assert read(InviteExternalId, f" {str(one).upper()} ") == one


@pytest.mark.parametrize("raw", ["", "12", "not-an-id"])
def test_it_is_not_just_anything(raw: str) -> None:
    """What else is in a link is refused before anybody looks for it."""
    with pytest.raises(InputValidationError):
        read(InviteExternalId, raw)
