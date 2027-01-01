"""Tests for email addresses."""

import pytest
from jupiter.framework.errors import InputValidationError
from jupiter.framework.realm.realm import DatabaseRealm, Realm, WebRealm
from octopon.core.common.email_address import EmailAddress
from octopon.core.testing.codecs import decoded_in, read, stored


@pytest.mark.parametrize("realm", [WebRealm, DatabaseRealm])
@pytest.mark.parametrize(
    "address", ["ada@example.com", "a@b.co", "ada@k.k.museum", "ada@почта.рф"]
)
def test_an_address_that_can_exist_is_accepted(
    realm: type[Realm], address: str
) -> None:
    """Short ones and international ones included."""
    assert decoded_in(EmailAddress, address, realm) == EmailAddress(address)


@pytest.mark.parametrize("address", ["k@k.k", "ada@example.c", "ada", "ada@localhost"])
def test_an_address_that_cannot_exist_is_refused_from_people(address: str) -> None:
    """No top-level domain has a single letter, on top of what is malformed."""
    with pytest.raises(InputValidationError):
        decoded_in(EmailAddress, address, WebRealm)


def test_what_is_stored_is_read_less_strictly() -> None:
    """Or an account could not be loaded once the check gets stricter."""
    assert stored(EmailAddress("ada@example.com")) == "ada@example.com"
    assert read(EmailAddress, "k@k.k") == EmailAddress("k@k.k")


def test_the_same_address_can_be_written_in_capitals() -> None:
    """Which is how some people write theirs."""
    ada = EmailAddress("ada@example.com")

    assert ada.is_same_as(EmailAddress("Ada@Example.COM"))
    assert not ada.is_same_as(EmailAddress("bob@example.com"))
