"""Who somebody is, as Apple says."""

import json
from dataclasses import dataclass

from octopon.core.common.email_address import (
    EmailAddress,
    EmailAddressDatabaseDecoder,
)
from octopon.core.users.name import UserName
from octopon.core.users.oauth.refresh_token_encrypted import OauthRefreshTokenEncrypted
from octopon.core.users.sub.auth_apple.subject_id import AppleSubjectId


@dataclass(frozen=True)
class AppleUserInfo:
    """Who somebody is, as Apple says."""

    subject_id: AppleSubjectId
    # Of Apple's own making, for whoever hides theirs. What is sent there reaches them.
    email_address: EmailAddress
    name: UserName
    # Whether Apple knows that the address is theirs.
    verified: bool
    refresh_token: OauthRefreshTokenEncrypted | None

    @staticmethod
    def from_claims(
        claims: dict[str, object],
        user_json: str | None,
        refresh_token: OauthRefreshTokenEncrypted | None,
    ) -> "AppleUserInfo":
        """What the token of Apple says of them. It fails if that is too little.

        Their name is not in it. Apple says that only the first time, next to the code.
        """
        email_address = EmailAddressDatabaseDecoder().decode(str(claims["email"]))
        return AppleUserInfo(
            subject_id=AppleSubjectId(str(claims["sub"])),
            email_address=email_address,
            name=UserName.or_from_address(_name_in(user_json), email_address),
            # Apple writes it as text or not, as it likes.
            verified=claims["email_verified"] in (True, "true"),
            refresh_token=refresh_token,
        )


def _name_in(user_json: str | None) -> str:
    """The name that Apple gave, or nothing if there is none to find.

    It comes by way of the browser, so it can be anything. It only says what they are called.
    """
    try:
        name = json.loads(user_json or "{}")["name"]
        parts = [name.get("firstName"), name.get("lastName")]
    except (ValueError, KeyError, TypeError, AttributeError):
        return ""
    return " ".join(part for part in parts if isinstance(part, str))
