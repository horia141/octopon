"""What asks Google who somebody is."""

import asyncio
import logging
from typing import Final
from urllib.parse import urlencode

import httpx
import jwt
from jupiter.framework.errors import InputValidationError
from octopon.core.common.system_url import SystemUrl
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.oauth.redirect_state import OauthRedirectState
from octopon.core.users.oauth.refresh_token_encrypted import OauthRefreshTokenEncrypted
from octopon.core.users.sub.auth_google.user_info import GoogleUserInfo

# What Google says about itself at https://accounts.google.com/.well-known/openid-configuration.
_AUTHORISATION_URL: Final[str] = "https://accounts.google.com/o/oauth2/v2/auth"
_TOKEN_URL: Final[str] = "https://oauth2.googleapis.com/token"  # nosec B105
_KEYS_URL: Final[str] = "https://www.googleapis.com/oauth2/v3/certs"
_ISSUERS: Final[list[str]] = ["https://accounts.google.com", "accounts.google.com"]
# How far the clock of this machine may be from that of Google.
_LEEWAY_SECS: Final[int] = 30

LOGGER = logging.getLogger(__name__)


class GoogleOauthClient:
    """What asks Google who somebody is.

    Somebody goes to the page that `start_sign_in` gives, says yes there, and comes back with a
    code. `get_user_info` exchanges that for who they are.
    """

    _client_id: Final[str]
    _client_secret: Final[str]
    _refresh_token_encryption_key: Final[str]
    _transport: Final[httpx.AsyncBaseTransport | None]
    _keys: Final[jwt.PyJWKClient]

    def __init__(
        self,
        *,
        client_id: str,
        client_secret: str,
        refresh_token_encryption_key: str,
        transport: httpx.AsyncBaseTransport | None = None,
        keys: jwt.PyJWKClient | None = None,
    ) -> None:
        """Constructor. The last two are for tests, which do not ask Google."""
        self._client_id = client_id
        self._client_secret = client_secret
        self._refresh_token_encryption_key = refresh_token_encryption_key
        self._transport = transport
        self._keys = keys or jwt.PyJWKClient(_KEYS_URL)

    def start_sign_in(
        self,
        ready_url: SystemUrl,
        callback_success_url: SystemUrl,
        callback_failure_url: SystemUrl,
    ) -> tuple[SystemUrl, str]:
        """The page of Google to go to, and the state that comes back from it."""
        state = OauthRedirectState.new(
            callback_success_url, callback_failure_url
        ).signed(self._client_secret)
        query = urlencode(
            {
                "client_id": self._client_id,
                "redirect_uri": ready_url.the_url,
                "response_type": "code",
                "scope": "openid email profile",
                "state": state,
                # Without these two there is no refresh token.
                "access_type": "offline",
                "prompt": "consent",
            }
        )
        return SystemUrl(f"{_AUTHORISATION_URL}?{query}"), state

    def check_state(self, state: str) -> OauthRedirectState:
        """What a state that somebody came back with says, if it is one of ours."""
        return OauthRedirectState.from_signed(state, self._client_secret)

    async def get_user_info(
        self, code: OauthCode, ready_url: SystemUrl
    ) -> GoogleUserInfo:
        """Who somebody is, for the code that they came back with.

        The address has to be the one that they came back to, which Google checks.
        """
        try:
            async with httpx.AsyncClient(
                timeout=30.0, transport=self._transport
            ) as client:
                response = await client.post(
                    _TOKEN_URL,
                    data={
                        "client_id": self._client_id,
                        "client_secret": self._client_secret,
                        "code": code.code_raw,
                        "grant_type": "authorization_code",
                        "redirect_uri": ready_url.the_url,
                    },
                )
            if response.is_error:
                # It says what is wrong with the code or the client, and has no secrets.
                LOGGER.warning(
                    "Google answered %s: %s", response.status_code, response.text
                )
            response.raise_for_status()
            token = response.json()
            # The keys of Google are asked for with something that blocks.
            claims = await asyncio.to_thread(self._check_id_token, token["id_token"])
            refresh_token = token.get("refresh_token")
            return GoogleUserInfo.from_claims(
                claims,
                (
                    OauthRefreshTokenEncrypted.from_plain(
                        refresh_token, self._refresh_token_encryption_key
                    )
                    if refresh_token
                    else None
                ),
            )
        except (httpx.HTTPError, jwt.PyJWTError, KeyError, ValueError) as err:
            LOGGER.exception("Could not find out who somebody is at Google")
            raise InputValidationError(
                "Signing in with Google did not work. Please try again."
            ) from err

    def _check_id_token(self, id_token: str) -> dict[str, object]:
        """What Google says in a token, once we know that it is from Google and for us."""
        return jwt.decode(
            id_token,
            self._keys.get_signing_key_from_jwt(id_token).key,
            algorithms=["RS256"],
            audience=self._client_id,
            issuer=_ISSUERS,
            leeway=_LEEWAY_SECS,
            options={"require": ["exp", "iss", "aud", "sub"]},
        )
