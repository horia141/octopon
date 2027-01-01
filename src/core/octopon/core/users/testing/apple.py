"""What stands in for Apple in a test."""

from typing import Final

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.system_url import SystemUrl
from octopon.core.users.name import UserName
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.oauth.refresh_token_encrypted import OauthRefreshTokenEncrypted
from octopon.core.users.sub.auth_apple.oauth_client import AppleOauthClient
from octopon.core.users.sub.auth_apple.subject_id import AppleSubjectId
from octopon.core.users.sub.auth_apple.user_info import AppleUserInfo
from octopon.core.users.testing.google import REFRESH_TOKEN_KEY

_PRIVATE_KEY: Final[str] = (
    ec.generate_private_key(ec.SECP256R1())
    .private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    .decode()
)


def apple_refresh_token(plain: str = "refresh-1") -> OauthRefreshTokenEncrypted:
    """What Apple gives us to give back, as we keep it."""
    return OauthRefreshTokenEncrypted.from_plain(plain, REFRESH_TOKEN_KEY)


def apple_user_info(
    subject_id: str = "apple-1",
    email_address: str = "bob@example.com",
    *,
    name: str = "Bob",
    verified: bool = True,
    refresh_token: str | None = "refresh-1",
) -> AppleUserInfo:
    """What Apple says about somebody."""
    return AppleUserInfo(
        subject_id=AppleSubjectId(subject_id),
        email_address=EmailAddress(email_address),
        name=UserName(name),
        verified=verified,
        refresh_token=(
            None if refresh_token is None else apple_refresh_token(refresh_token)
        ),
    )


class FakeAppleOauthClient(AppleOauthClient):
    """Says who somebody is without asking Apple. The page to go to is the real one."""

    # Who comes back, whatever their code is.
    who: AppleUserInfo
    # Each code that was exchanged, with where Apple sent whoever has it, if it did not come from
    # their phone, and what it said.
    exchanged: list[tuple[str, SystemUrl | None, str | None]]
    # What Apple says about a token later on: the one that replaces it, or none.
    by_now: dict[str, OauthRefreshTokenEncrypted | Exception | None]
    # What Apple took back.
    revoked: list[str]
    # Whether it cannot be reached.
    is_down: bool

    def __init__(self) -> None:
        """Constructor."""
        super().__init__(
            team_id="TEAM",
            key_id="KEY",
            services_id="com.example.app",
            native_client_id="com.example.mobile",
            private_key=_PRIVATE_KEY,
            refresh_token_encryption_key=REFRESH_TOKEN_KEY,
        )
        self.who = apple_user_info()
        self.exchanged = []
        self.by_now = {}
        self.revoked = []
        self.is_down = False

    async def get_user_info(
        self, code: OauthCode, ready_url: SystemUrl, user_json: str | None
    ) -> AppleUserInfo:
        """Who the test says."""
        self.exchanged.append((code.code_raw, ready_url, user_json))
        return self.who

    async def get_user_info_from_native_code(
        self, code: OauthCode, user_json: str | None
    ) -> AppleUserInfo:
        """Who the test says."""
        self.exchanged.append((code.code_raw, None, user_json))
        return self.who

    async def check_again(
        self, refresh_token: OauthRefreshTokenEncrypted
    ) -> OauthRefreshTokenEncrypted | None:
        """What the test says about the token."""
        by_now = self.by_now[refresh_token.to_plain(REFRESH_TOKEN_KEY)]
        if isinstance(by_now, Exception):
            raise by_now
        return by_now

    async def revoke(self, refresh_token: OauthRefreshTokenEncrypted) -> None:
        """Take it back, unless the test says that it cannot be reached."""
        if self.is_down:
            raise Exception("Apple cannot be reached")
        self.revoked.append(refresh_token.to_plain(REFRESH_TOKEN_KEY))
