"""Who somebody is, as Google says."""

from dataclasses import dataclass

from octopon.core.common.email_address import (
    EmailAddress,
    EmailAddressDatabaseDecoder,
)
from octopon.core.users.name import UserName
from octopon.core.users.oauth.refresh_token_encrypted import OauthRefreshTokenEncrypted
from octopon.core.users.sub.auth_google.subject_id import GoogleSubjectId


@dataclass(frozen=True)
class GoogleUserInfo:
    """Who somebody is, as Google says."""

    subject_id: GoogleSubjectId
    email_address: EmailAddress
    name: UserName
    # Whether Google knows that the address is theirs.
    verified: bool
    # Google can leave it out for somebody who said yes before.
    refresh_token: OauthRefreshTokenEncrypted | None

    @staticmethod
    def from_claims(
        claims: dict[str, object], refresh_token: OauthRefreshTokenEncrypted | None
    ) -> "GoogleUserInfo":
        """What the token of Google says of them. It fails if that is too little."""
        email_address = EmailAddressDatabaseDecoder().decode(str(claims["email"]))
        return GoogleUserInfo(
            subject_id=GoogleSubjectId(str(claims["sub"])),
            email_address=email_address,
            name=UserName.or_from_address(str(claims.get("name") or ""), email_address),
            verified=claims["email_verified"] is True,
            refresh_token=refresh_token,
        )
