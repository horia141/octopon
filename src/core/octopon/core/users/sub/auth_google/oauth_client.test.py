"""Tests for what asks Google who somebody is."""

import time
import urllib.parse
from collections.abc import Callable
from types import SimpleNamespace
from typing import Any

import httpx
import jwt
import pytest
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.asymmetric import rsa
from jupiter.framework.errors import InputValidationError
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.system_url import SystemUrl
from octopon.core.users.name import UserName
from octopon.core.users.oauth.access_revoked import OauthAccessRevokedError
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.oauth.refresh_token_encrypted import OauthRefreshTokenEncrypted
from octopon.core.users.sub.auth_google.oauth_client import GoogleOauthClient
from octopon.core.users.sub.auth_google.subject_id import GoogleSubjectId

_CLIENT_ID = "client-id.apps.googleusercontent.com"
_KEY = Fernet.generate_key().decode()
_PRIVATE_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
_ANOTHER_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
_READY = SystemUrl("https://app.example.com/ready")
_SUCCESS = SystemUrl("https://app.example.com/success")
_FAILURE = SystemUrl("https://app.example.com/failure")


class _Keys(jwt.PyJWKClient):
    """The key of the test, where Google has its own."""

    def get_signing_key_from_jwt(self, token: str | bytes) -> Any:
        """The one that there is."""
        return SimpleNamespace(key=_PRIVATE_KEY.public_key())


def _client(
    answer: Callable[[httpx.Request], httpx.Response] | None = None,
) -> GoogleOauthClient:
    return GoogleOauthClient(
        client_id=_CLIENT_ID,
        client_secret="client-secret",  # nosec B106
        refresh_token_encryption_key=_KEY,
        transport=None if answer is None else httpx.MockTransport(answer),
        keys=_Keys("https://example.com"),
    )


def _id_token(key: rsa.RSAPrivateKey = _PRIVATE_KEY, **claims: object) -> str:
    now = int(time.time())
    return jwt.encode(
        {
            "iss": "https://accounts.google.com",
            "aud": _CLIENT_ID,
            "iat": now,
            "exp": now + 600,
            "sub": "110169484474386276334",
            "email": "ada@example.com",
            "email_verified": True,
            "name": "Ada Lovelace",
        }
        | claims,
        key,
        algorithm="RS256",
    )


def _token(**changes: object) -> httpx.Response:
    return httpx.Response(
        200, json={"id_token": _id_token(), "refresh_token": "1//refresh"} | changes
    )


def test_somebody_goes_to_google_and_comes_back_with_the_same_state() -> None:
    """Which is ours, and says where they go then."""
    url, state = _client().start_sign_in(_READY, _SUCCESS, _FAILURE)

    query = urllib.parse.parse_qs(urllib.parse.urlparse(url.the_url).query)
    assert url.the_url.startswith("https://accounts.google.com/o/oauth2/v2/auth?")
    assert query["client_id"] == [_CLIENT_ID]
    assert query["redirect_uri"] == [_READY.the_url]
    assert query["scope"] == ["openid email profile"]
    assert query["access_type"] == ["offline"]
    assert query["state"] == [state]
    checked = _client().check_state(state)
    assert checked.callback_success_url == _SUCCESS
    assert checked.callback_failure_url == _FAILURE


def test_a_state_of_somebody_else_is_refused() -> None:
    """The secret that we have for Google is what makes it ours."""
    with pytest.raises(InputValidationError, match="not started here"):
        _client().check_state("made-up")


async def test_a_code_is_exchanged_for_who_they_are() -> None:
    """The token to ask again with is encrypted at once."""
    asked: list[dict[str, list[str]]] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == "https://oauth2.googleapis.com/token"
        asked.append(urllib.parse.parse_qs(request.content.decode()))
        return _token()

    info = await _client(answer).get_user_info(OauthCode("the-code"), _READY)

    [sent] = asked
    assert sent["code"] == ["the-code"]
    assert sent["redirect_uri"] == [_READY.the_url]
    assert sent["client_secret"] == ["client-secret"]
    assert info.subject_id == GoogleSubjectId("110169484474386276334")
    assert info.email_address == EmailAddress("ada@example.com")
    assert info.name == UserName("Ada Lovelace")
    assert info.verified
    assert info.refresh_token is not None
    assert info.refresh_token.to_plain(_KEY) == "1//refresh"


async def test_a_code_from_their_phone_came_back_to_no_address() -> None:
    """Google gives it for the client of the web UI, so the rest is the same."""
    asked: list[dict[str, list[str]]] = []

    def answer(request: httpx.Request) -> httpx.Response:
        asked.append(urllib.parse.parse_qs(request.content.decode()))
        return _token()

    info = await _client(answer).get_user_info_from_native_code(OauthCode("the-code"))

    [sent] = asked
    assert sent["code"] == ["the-code"]
    assert "redirect_uri" not in sent
    assert info.email_address == EmailAddress("ada@example.com")


async def test_there_can_be_no_token_to_ask_again_with() -> None:
    """For somebody who said yes before."""
    info = await _client(lambda _: _token(refresh_token=None)).get_user_info(
        OauthCode("the-code"), _READY
    )

    assert info.refresh_token is None


def _unreachable(request: httpx.Request) -> httpx.Response:
    raise httpx.ConnectError("no network", request=request)


@pytest.mark.parametrize(
    "answer",
    [
        pytest.param(_unreachable, id="unreachable"),
        pytest.param(
            lambda _: httpx.Response(400, json={"error": "invalid_grant"}),
            id="used-code",
        ),
        pytest.param(lambda _: httpx.Response(200, text="<html>"), id="not-json"),
        pytest.param(lambda _: httpx.Response(200, json={}), id="no-token"),
        pytest.param(
            lambda _: _token(id_token=_id_token(aud="another-client")),
            id="for-another-client",
        ),
        pytest.param(
            lambda _: _token(id_token=_id_token(iss="https://example.com")),
            id="not-from-google",
        ),
        pytest.param(
            lambda _: _token(id_token=_id_token(key=_ANOTHER_KEY)), id="forged"
        ),
        pytest.param(
            lambda _: _token(id_token=_id_token(exp=int(time.time()) - 60)),
            id="expired",
        ),
        pytest.param(
            lambda _: _token(id_token=_id_token(email="nonsense")), id="no-address"
        ),
    ],
)
async def test_whatever_goes_wrong_they_can_try_again(
    answer: Callable[[httpx.Request], httpx.Response],
) -> None:
    """What exactly it was is in the log, and is not for them."""
    with pytest.raises(InputValidationError, match="Please try again"):
        await _client(answer).get_user_info(OauthCode("the-code"), _READY)


_OUR_TOKEN = OauthRefreshTokenEncrypted.from_plain("1//refresh", _KEY)


@pytest.mark.parametrize("another", [None, "1//another"])
async def test_google_says_who_they_are_by_now(another: str | None) -> None:
    """For the token that it gave when they were here, which it can replace."""
    asked: list[dict[str, list[str]]] = []

    def answer(request: httpx.Request) -> httpx.Response:
        if str(request.url) == "https://oauth2.googleapis.com/token":
            asked.append(urllib.parse.parse_qs(request.content.decode()))
            return httpx.Response(
                200, json={"access_token": "ya29.access", "refresh_token": another}
            )
        assert str(request.url) == "https://openidconnect.googleapis.com/v1/userinfo"
        assert request.headers["Authorization"] == "Bearer ya29.access"
        return httpx.Response(
            200,
            json={
                "sub": "110169484474386276334",
                "name": "Ada King",
                "email": "king@example.com",
                "email_verified": True,
            },
        )

    info = await _client(answer).get_user_info_again(_OUR_TOKEN)

    [sent] = asked
    assert sent["grant_type"] == ["refresh_token"]
    assert sent["refresh_token"] == ["1//refresh"]
    assert sent["client_secret"] == ["client-secret"]
    assert info.name == UserName("Ada King")
    assert info.email_address == EmailAddress("king@example.com")
    assert info.verified
    token = info.refresh_token
    assert (token and token.to_plain(_KEY)) == another


async def test_says_when_google_does_not_take_our_token_any_more() -> None:
    """Which is not the same as something going wrong. That can be gone the next time."""
    with pytest.raises(OauthAccessRevokedError):
        await _client(
            lambda _: httpx.Response(400, json={"error": "invalid_grant"})
        ).get_user_info_again(_OUR_TOKEN)
    with pytest.raises(httpx.HTTPStatusError):
        await _client(
            lambda _: httpx.Response(401, json={"error": "invalid_client"})
        ).get_user_info_again(_OUR_TOKEN)
