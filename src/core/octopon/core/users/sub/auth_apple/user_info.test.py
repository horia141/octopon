"""Tests for who somebody is, as Apple says."""

import json

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.common.email_address import EmailAddress
from octopon.core.users.name import UserName
from octopon.core.users.sub.auth_apple.subject_id import AppleSubjectId
from octopon.core.users.sub.auth_apple.user_info import AppleUserInfo

_CLAIMS: dict[str, object] = {
    "sub": "001234.abcdef0123456789.1234",
    "email": "ada@example.com",
    "email_verified": True,
}


def test_is_what_the_token_says_and_what_came_next_to_the_code() -> None:
    """Which is where Apple says the name."""
    user = {
        "name": {"firstName": "Ada", "lastName": "Lovelace"},
        # The one in the token counts, as anybody can write this one.
        "email": "grace@example.com",
    }

    assert AppleUserInfo.from_claims(_CLAIMS, json.dumps(user), None) == AppleUserInfo(
        subject_id=AppleSubjectId("001234.abcdef0123456789.1234"),
        email_address=EmailAddress("ada@example.com"),
        name=UserName("Ada Lovelace"),
        verified=True,
        refresh_token=None,
    )


@pytest.mark.parametrize(
    ("user_json", "name"),
    [
        ('{"name": {"firstName": "Ada"}}', "Ada"),
        ('{"name": {"firstName": null, "lastName": "Lovelace"}}', "Lovelace"),
        ('{"name": {"firstName": 7, "lastName": " "}}', "ada"),
        ('{"name": "Ada"}', "ada"),
        ('{"name": null}', "ada"),
        ("{}", "ada"),
        ("[]", "ada"),
        ("nonsense", "ada"),
        ("", "ada"),
        (None, "ada"),
    ],
)
def test_the_name_can_be_missing(user_json: str | None, name: str) -> None:
    """In whichever way. Then it is the start of the address."""
    info = AppleUserInfo.from_claims(_CLAIMS, user_json, None)

    assert info.name == UserName(name)


@pytest.mark.parametrize(
    ("said", "verified"),
    [(True, True), ("true", True), (False, False), ("false", False), (None, False)],
)
def test_an_address_is_theirs_only_if_apple_says_so(
    said: object, verified: bool
) -> None:
    """It can say that as text too."""
    info = AppleUserInfo.from_claims(_CLAIMS | {"email_verified": said}, None, None)

    assert info.verified == verified


def test_there_is_nobody_without_an_address() -> None:
    """Left out, or not one."""
    with pytest.raises(InputValidationError):
        AppleUserInfo.from_claims(_CLAIMS | {"email": "nonsense"}, None, None)
    with pytest.raises(KeyError):
        AppleUserInfo.from_claims({"sub": "1", "email_verified": True}, None, None)
