"""What asks Apple who somebody is."""

import asyncio
import logging
import re
import time
from typing import Final
from urllib.parse import urlencode

import httpx
import jwt
from jupiter.framework.errors import InputValidationError
from octopon.core.common.system_url import SystemUrl
from octopon.core.users.oauth.access_revoked import OauthAccessRevokedError
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.oauth.redirect_state import OauthRedirectState
from octopon.core.users.oauth.refresh_token_encrypted import OauthRefreshTokenEncrypted
from octopon.core.users.sub.auth_apple.user_info import AppleUserInfo

# What Apple says about itself at https://appleid.apple.com/.well-known/openid-configuration.
_AUTHORISATION_URL: Final[str] = "https://appleid.apple.com/auth/authorize"
_TOKEN_URL: Final[str] = "https://appleid.apple.com/auth/token"  # nosec B105
_REVOKE_URL: Final[str] = "https://appleid.apple.com/auth/revoke"
_KEYS_URL: Final[str] = "https://appleid.apple.com/auth/keys"
_ISSUER: Final[str] = "https://appleid.apple.com"
# How far the clock of this machine may be from that of Apple.
_LEEWAY_SECS: Final[int] = 30
# There is a new one for each request.
_CLIENT_SECRET_LIFETIME_SECS: Final[int] = 5 * 60

_PEM_BODY: Final[re.Pattern[str]] = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----(.*?)-----END [A-Z ]*PRIVATE KEY-----", re.S
)

LOGGER = logging.getLogger(__name__)


def _normalize_pem(raw: str) -> str:
    r"""The key as it is in the file of Apple, whatever became of its lines in a variable.

    They can be a literal ``\n`` or a space there, and the first and last can be missing.
    """
    pem = raw.replace("\\n", "\n")
    match = _PEM_BODY.search(pem)
    body = re.sub(r"\s+", "", match.group(1) if match else pem)
    lines = [body[i : i + 64] for i in range(0, len(body), 64)]
    return "\n".join(
        ["-----BEGIN PRIVATE KEY-----", *lines, "-----END PRIVATE KEY-----", ""]
    )


class AppleOauthClient:
    """What asks Apple who somebody is.

    Somebody goes to the page that `start_sign_in` gives, says yes there, and comes back with a
    code. `get_user_info` exchanges that for who they are. `check_again` checks later on
    that this is still so, and `revoke` gives back what we got.
    """

    _team_id: Final[str]
    _key_id: Final[str]
    _services_id: Final[str]
    _private_key: Final[str]
    _refresh_token_encryption_key: Final[str]
    _transport: Final[httpx.AsyncBaseTransport | None]
    _keys: Final[jwt.PyJWKClient]

    def __init__(
        self,
        *,
        team_id: str,
        key_id: str,
        services_id: str,
        private_key: str,
        refresh_token_encryption_key: str,
        transport: httpx.AsyncBaseTransport | None = None,
        keys: jwt.PyJWKClient | None = None,
    ) -> None:
        """Constructor. The last two are for tests, which do not ask Apple.

        The private key is only looked at when it is needed, so that a program with the fake
        one starts.
        """
        self._team_id = team_id
        self._key_id = key_id
        self._services_id = services_id
        self._private_key = _normalize_pem(private_key)
        self._refresh_token_encryption_key = refresh_token_encryption_key
        self._transport = transport
        self._keys = keys or jwt.PyJWKClient(_KEYS_URL)

    def start_sign_in(
        self,
        ready_url: SystemUrl,
        callback_success_url: SystemUrl,
        callback_failure_url: SystemUrl,
    ) -> tuple[SystemUrl, str]:
        """The page of Apple to go to, and the state that comes back from it."""
        state = OauthRedirectState.new(
            callback_success_url, callback_failure_url
        ).signed(self._private_key)
        query = urlencode(
            {
                "client_id": self._services_id,
                "redirect_uri": ready_url.the_url,
                "response_type": "code",
                "scope": "name email",
                # Apple wants this one for whoever asks for a name or an address.
                "response_mode": "form_post",
                "state": state,
            }
        )
        return SystemUrl(f"{_AUTHORISATION_URL}?{query}"), state

    def check_state(self, state: str) -> OauthRedirectState:
        """What a state that somebody came back with says, if it is one of ours."""
        return OauthRedirectState.from_signed(state, self._private_key)

    async def get_user_info(
        self, code: OauthCode, ready_url: SystemUrl, user_json: str | None
    ) -> AppleUserInfo:
        """Who somebody is, for the code and what else they came back with.

        The address has to be the one that they came back to, which Apple checks.
        """
        try:
            response = await self._post(
                _TOKEN_URL,
                {
                    "code": code.code_raw,
                    "grant_type": "authorization_code",
                    "redirect_uri": ready_url.the_url,
                },
            )
            token = response.json()
            # The keys of Apple are asked for with something that blocks.
            claims = await asyncio.to_thread(self._check_id_token, token["id_token"])
            return AppleUserInfo.from_claims(
                claims, user_json, self._refresh_token_of(token)
            )
        except (httpx.HTTPError, jwt.PyJWTError, KeyError, ValueError) as err:
            LOGGER.exception("Could not find out who somebody is at Apple")
            raise InputValidationError(
                "Signing in with Apple did not work. Please try again."
            ) from err

    async def check_again(
        self, refresh_token: OauthRefreshTokenEncrypted
    ) -> OauthRefreshTokenEncrypted | None:
        """Check that Apple still knows somebody. It does not say who they are by now.

        It fails with `OauthAccessRevokedError` if they do not want that any more. What it gives is
        the token that replaces the one that we have, if there is one.
        """
        try:
            response = await self._post(
                _TOKEN_URL,
                {
                    "grant_type": "refresh_token",
                    "refresh_token": refresh_token.to_plain(
                        self._refresh_token_encryption_key
                    ),
                },
            )
        except httpx.HTTPStatusError as err:
            if OauthAccessRevokedError.is_said_by(err.response):
                raise OauthAccessRevokedError(
                    "Apple does not take our token any more"
                ) from err
            raise
        return self._refresh_token_of(response.json())

    async def revoke(self, refresh_token: OauthRefreshTokenEncrypted) -> None:
        """Give back what we got for somebody. Apple wants that when their account closes."""
        await self._post(
            _REVOKE_URL,
            {
                "token": refresh_token.to_plain(self._refresh_token_encryption_key),
                "token_type_hint": "refresh_token",  # nosec B105
            },
        )

    async def _post(self, url: str, data: dict[str, str]) -> httpx.Response:
        async with httpx.AsyncClient(timeout=30.0, transport=self._transport) as client:
            response = await client.post(
                url,
                data=data
                | {
                    "client_id": self._services_id,
                    "client_secret": self._client_secret(),
                },
            )
        if response.is_error:
            # It says what is wrong with the code or the client, and has no secrets.
            LOGGER.warning("Apple answered %s: %s", response.status_code, response.text)
        response.raise_for_status()
        return response

    def _refresh_token_of(
        self, token: dict[str, str]
    ) -> OauthRefreshTokenEncrypted | None:
        plain = token.get("refresh_token")
        if not plain:
            return None
        return OauthRefreshTokenEncrypted.from_plain(
            plain, self._refresh_token_encryption_key
        )

    def _client_secret(self) -> str:
        """What says that it is us. Apple has no secret for us, only the other half of our key."""
        now = int(time.time())
        return jwt.encode(
            {
                "iss": self._team_id,
                "iat": now,
                "exp": now + _CLIENT_SECRET_LIFETIME_SECS,
                "aud": _ISSUER,
                "sub": self._services_id,
            },
            self._private_key,
            algorithm="ES256",
            headers={"kid": self._key_id},
        )

    def _check_id_token(self, id_token: str) -> dict[str, object]:
        """What Apple says in a token, once we know that it is from Apple and for us."""
        return jwt.decode(
            id_token,
            self._keys.get_signing_key_from_jwt(id_token).key,
            algorithms=["RS256"],
            audience=self._services_id,
            issuer=_ISSUER,
            leeway=_LEEWAY_SECS,
            options={"require": ["exp", "iss", "aud", "sub"]},
        )
