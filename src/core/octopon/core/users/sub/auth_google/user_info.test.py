"""Tests for who somebody is, as Google says."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.common.email_address import EmailAddress
from octopon.core.users.name import UserName
from octopon.core.users.sub.auth_google.subject_id import GoogleSubjectId
from octopon.core.users.sub.auth_google.user_info import GoogleUserInfo

_CLAIMS: dict[str, object] = {
    "sub": "110169484474386276334",
    "email": "ada@example.com",
    "email_verified": True,
    "name": "Ada Lovelace",
}


def test_is_what_the_token_says() -> None:
    """With the address as we write them."""
    assert GoogleUserInfo.from_claims(_CLAIMS, None) == GoogleUserInfo(
        subject_id=GoogleSubjectId("110169484474386276334"),
        email_address=EmailAddress("ada@example.com"),
        name=UserName("Ada Lovelace"),
        verified=True,
        refresh_token=None,
    )


@pytest.mark.parametrize("verified", [False, "false", None])
def test_an_address_is_theirs_only_if_google_says_so(verified: object) -> None:
    """And who has no name there gets one from it."""
    info = GoogleUserInfo.from_claims(
        _CLAIMS | {"email_verified": verified, "name": None}, None
    )

    assert not info.verified
    assert info.name == UserName("ada")


def test_there_is_nobody_without_an_address() -> None:
    """Left out, or not one."""
    with pytest.raises(InputValidationError):
        GoogleUserInfo.from_claims(_CLAIMS | {"email": "nonsense"}, None)
    with pytest.raises(KeyError):
        GoogleUserInfo.from_claims({"sub": "1", "email_verified": True}, None)
