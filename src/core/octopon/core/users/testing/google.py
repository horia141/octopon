"""What stands in for Google in a test."""

from typing import Final

from cryptography.fernet import Fernet
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.system_url import SystemUrl
from octopon.core.users.name import UserName
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.oauth.refresh_token_encrypted import OauthRefreshTokenEncrypted
from octopon.core.users.sub.auth_google.oauth_client import GoogleOauthClient
from octopon.core.users.sub.auth_google.subject_id import GoogleSubjectId
from octopon.core.users.sub.auth_google.user_info import GoogleUserInfo

REFRESH_TOKEN_KEY: Final[str] = Fernet.generate_key().decode()


def google_refresh_token(plain: str = "refresh-1") -> OauthRefreshTokenEncrypted:
    """What Google gives to ask again with, as we keep it."""
    return OauthRefreshTokenEncrypted.from_plain(plain, REFRESH_TOKEN_KEY)


def google_user_info(
    subject_id: str = "google-1",
    email_address: str = "bob@example.com",
    *,
    name: str = "Bob",
    verified: bool = True,
    refresh_token: str | None = "refresh-1",
) -> GoogleUserInfo:
    """What Google says about somebody."""
    return GoogleUserInfo(
        subject_id=GoogleSubjectId(subject_id),
        email_address=EmailAddress(email_address),
        name=UserName(name),
        verified=verified,
        refresh_token=(
            None if refresh_token is None else google_refresh_token(refresh_token)
        ),
    )


class FakeGoogleOauthClient(GoogleOauthClient):
    """Says who somebody is without asking Google. The page to go to is the real one."""

    # Who comes back, whatever their code is.
    who: GoogleUserInfo
    # Each code that was exchanged, with where Google sent whoever has it, if it did not come from
    # their phone.
    exchanged: list[tuple[str, SystemUrl | None]]
    # What Google says about somebody later on, by the token that we have for them.
    by_now: dict[str, GoogleUserInfo | Exception]

    def __init__(self) -> None:
        """Constructor."""
        super().__init__(
            client_id="client-id.apps.googleusercontent.com",
            client_secret="client-secret",  # nosec B106
            refresh_token_encryption_key=REFRESH_TOKEN_KEY,
        )
        self.who = google_user_info()
        self.exchanged = []
        self.by_now = {}

    async def get_user_info(
        self, code: OauthCode, ready_url: SystemUrl
    ) -> GoogleUserInfo:
        """Who the test says."""
        self.exchanged.append((code.code_raw, ready_url))
        return self.who

    async def get_user_info_from_native_code(self, code: OauthCode) -> GoogleUserInfo:
        """Who the test says."""
        self.exchanged.append((code.code_raw, None))
        return self.who

    async def get_user_info_again(
        self, refresh_token: OauthRefreshTokenEncrypted
    ) -> GoogleUserInfo:
        """What the test says about whoever has the token."""
        by_now = self.by_now[refresh_token.to_plain(REFRESH_TOKEN_KEY)]
        if isinstance(by_now, Exception):
            raise by_now
        return by_now
