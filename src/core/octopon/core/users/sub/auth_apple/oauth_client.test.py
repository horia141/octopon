"""Tests for what asks Apple who somebody is."""

import time
import urllib.parse
from collections.abc import Callable
from types import SimpleNamespace
from typing import Any

import httpx
import jwt
import pytest
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec, rsa
from jupiter.framework.errors import InputValidationError
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.system_url import SystemUrl
from octopon.core.users.name import UserName
from octopon.core.users.oauth.access_revoked import OauthAccessRevokedError
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.oauth.refresh_token_encrypted import OauthRefreshTokenEncrypted
from octopon.core.users.sub.auth_apple.oauth_client import AppleOauthClient
from octopon.core.users.sub.auth_apple.subject_id import AppleSubjectId

_SERVICES_ID = "com.example.app"
_NATIVE_ID = "com.example.mobile"
_KEY = Fernet.generate_key().decode()
_APPLES_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
_ANOTHER_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
_OUR_KEY = ec.generate_private_key(ec.SECP256R1())
_PEM = _OUR_KEY.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption(),
).decode()
_READY = SystemUrl("https://app.example.com/ready")
_SUCCESS = SystemUrl("https://app.example.com/success")
_FAILURE = SystemUrl("https://app.example.com/failure")


class _Keys(jwt.PyJWKClient):
    """The key of the test, where Apple has its own."""

    def get_signing_key_from_jwt(self, token: str | bytes) -> Any:
        """The one that there is."""
        return SimpleNamespace(key=_APPLES_KEY.public_key())


def _client(
    answer: Callable[[httpx.Request], httpx.Response] | None = None,
    *,
    private_key: str = _PEM,
) -> AppleOauthClient:
    return AppleOauthClient(
        team_id="TEAM",
        key_id="KEY",
        services_id=_SERVICES_ID,
        native_client_id=_NATIVE_ID,
        private_key=private_key,
        refresh_token_encryption_key=_KEY,
        transport=None if answer is None else httpx.MockTransport(answer),
        keys=_Keys("https://example.com"),
    )


def _id_token(key: rsa.RSAPrivateKey = _APPLES_KEY, **claims: object) -> str:
    now = int(time.time())
    return jwt.encode(
        {
            "iss": "https://appleid.apple.com",
            "aud": _SERVICES_ID,
            "iat": now,
            "exp": now + 600,
            "sub": "001234.abcdef0123456789.1234",
            "email": "ada@example.com",
            "email_verified": "true",
        }
        | claims,
        key,
        algorithm="RS256",
    )


def _token(**changes: object) -> httpx.Response:
    return httpx.Response(
        200, json={"id_token": _id_token(), "refresh_token": "1//refresh"} | changes
    )


def test_somebody_goes_to_apple_and_comes_back_with_the_same_state() -> None:
    """Which is ours, and says where they go then."""
    url, state = _client().start_sign_in(_READY, _SUCCESS, _FAILURE)

    query = urllib.parse.parse_qs(urllib.parse.urlparse(url.the_url).query)
    assert url.the_url.startswith("https://appleid.apple.com/auth/authorize?")
    assert query["client_id"] == [_SERVICES_ID]
    assert query["redirect_uri"] == [_READY.the_url]
    assert query["scope"] == ["name email"]
    assert query["response_mode"] == ["form_post"]
    assert query["state"] == [state]
    checked = _client().check_state(state)
    assert checked.callback_success_url == _SUCCESS
    assert checked.callback_failure_url == _FAILURE


def test_a_state_of_somebody_else_is_refused() -> None:
    """The key that we have for Apple is what makes it ours."""
    with pytest.raises(InputValidationError, match="not started here"):
        _client().check_state("made-up")


@pytest.mark.parametrize(
    "mangled",
    [
        _PEM.replace("\n", "\\n"),
        _PEM.replace("\n", " "),
        _PEM.replace("\n", "\r\n"),
        "".join(_PEM.splitlines()[1:-1]),
    ],
    ids=["escaped", "one-line", "windows", "only-the-middle"],
)
def test_our_key_is_the_same_however_it_was_written(mangled: str) -> None:
    """A variable of a program does not always keep its lines."""
    _, state = _client(private_key=mangled).start_sign_in(_READY, _SUCCESS, _FAILURE)

    assert _client().check_state(state).callback_success_url == _SUCCESS


def test_somebody_can_go_there_with_the_fake_key() -> None:
    """A program with that starts, and only fails once Apple is asked something."""
    client = _client(private_key="FAKEFAKE")

    _, state = client.start_sign_in(_READY, _SUCCESS, _FAILURE)

    assert client.check_state(state).callback_failure_url == _FAILURE


def _check_that_it_is_us(
    sent: dict[str, list[str]], client_id: str = _SERVICES_ID
) -> None:
    """The secret is one that only our key can have made, for a short while."""
    [secret] = sent["client_secret"]
    assert jwt.get_unverified_header(secret)["kid"] == "KEY"
    claims = jwt.decode(
        secret,
        _OUR_KEY.public_key(),
        algorithms=["ES256"],
        audience="https://appleid.apple.com",
    )
    assert claims["iss"] == "TEAM"
    assert sent["client_id"] == [client_id]
    assert claims["sub"] == client_id
    assert claims["exp"] - claims["iat"] == 300


async def test_a_code_is_exchanged_for_who_they_are() -> None:
    """The token that we give back later is encrypted at once."""
    asked: list[dict[str, list[str]]] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == "https://appleid.apple.com/auth/token"
        asked.append(urllib.parse.parse_qs(request.content.decode()))
        return _token()

    info = await _client(answer).get_user_info(
        OauthCode("the-code"), _READY, '{"name": {"firstName": "Ada"}}'
    )

    [sent] = asked
    assert sent["code"] == ["the-code"]
    assert sent["redirect_uri"] == [_READY.the_url]
    _check_that_it_is_us(sent)
    assert info.subject_id == AppleSubjectId("001234.abcdef0123456789.1234")
    assert info.email_address == EmailAddress("ada@example.com")
    assert info.name == UserName("Ada")
    assert info.verified
    assert info.refresh_token is not None
    assert info.refresh_token.to_plain(_KEY) == "1//refresh"


async def test_a_code_from_their_phone_is_for_the_mobile_app() -> None:
    """Which Apple knows by another id. They came back to no address."""
    asked: list[dict[str, list[str]]] = []

    def answer(request: httpx.Request) -> httpx.Response:
        asked.append(urllib.parse.parse_qs(request.content.decode()))
        return _token(id_token=_id_token(aud=_NATIVE_ID))

    info = await _client(answer).get_user_info_from_native_code(
        OauthCode("the-code"), '{"name": {"firstName": "Ada"}}'
    )

    [sent] = asked
    assert sent["code"] == ["the-code"]
    assert "redirect_uri" not in sent
    _check_that_it_is_us(sent, _NATIVE_ID)
    assert info.name == UserName("Ada")


async def test_what_apple_says_to_one_of_us_is_not_for_the_other() -> None:
    """Neither takes a token that says who somebody is to the other."""
    with pytest.raises(InputValidationError, match="Please try again"):
        await _client(lambda _: _token()).get_user_info_from_native_code(
            OauthCode("the-code"), None
        )


async def test_there_can_be_no_token() -> None:
    """Then there is nothing to give back either."""
    info = await _client(lambda _: _token(refresh_token=None)).get_user_info(
        OauthCode("the-code"), _READY, None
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
            id="not-from-apple",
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
        await _client(answer).get_user_info(OauthCode("the-code"), _READY, None)


async def test_a_wrong_key_is_no_different() -> None:
    """Such as the fake one. Apple is not even asked."""
    with pytest.raises(InputValidationError, match="Please try again"):
        await _client(_unreachable, private_key="FAKEFAKE").get_user_info(
            OauthCode("the-code"), _READY, None
        )


async def test_gives_back_what_it_got() -> None:
    """As Apple gave it to us, and not as we keep it. We do not know which of us it gave it to."""
    asked: list[dict[str, list[str]]] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == "https://appleid.apple.com/auth/revoke"
        asked.append(urllib.parse.parse_qs(request.content.decode()))
        return httpx.Response(200)

    await _client(answer).revoke(
        OauthRefreshTokenEncrypted.from_plain("r.refresh", _KEY)
    )

    for sent, client_id in zip(asked, [_SERVICES_ID, _NATIVE_ID], strict=True):
        assert sent["token"] == ["r.refresh"]
        assert sent["token_type_hint"] == ["refresh_token"]
        _check_that_it_is_us(sent, client_id)


def _only_knows(client_id: str) -> Callable[[httpx.Request], httpx.Response]:
    """Apple, with what it gave to one of us."""

    def answer(request: httpx.Request) -> httpx.Response:
        [asks] = urllib.parse.parse_qs(request.content.decode())["client_id"]
        if asks != client_id:
            return httpx.Response(400, json={"error": "invalid_grant"})
        return _token(refresh_token="r.another")  # nosec B106

    return answer


@pytest.mark.parametrize("client_id", [_SERVICES_ID, _NATIVE_ID])
async def test_it_is_enough_if_apple_knows_one_of_us(client_id: str) -> None:
    """As it gave it to only one."""
    client = _client(_only_knows(client_id))
    token = OauthRefreshTokenEncrypted.from_plain("r.refresh", _KEY)

    await client.revoke(token)
    another = await client.check_again(token)

    assert another is not None
    assert another.to_plain(_KEY) == "r.another"


@pytest.mark.parametrize("status", [400, 503])
async def test_says_when_apple_did_not_take_it(status: int) -> None:
    """Whoever asks decides what to do then."""
    token = OauthRefreshTokenEncrypted.from_plain("r.refresh", _KEY)

    with pytest.raises(httpx.HTTPStatusError):
        await _client(
            lambda _: httpx.Response(status, json={"error": "invalid_client"})
        ).revoke(token)


@pytest.mark.parametrize("unsure", [_SERVICES_ID, _NATIVE_ID])
async def test_one_of_us_is_not_enough_if_apple_cannot_say(unsure: str) -> None:
    """It may have been the other that it was given to. Both are tried all the same."""
    asked: list[str] = []

    def answer(request: httpx.Request) -> httpx.Response:
        [asks] = urllib.parse.parse_qs(request.content.decode())["client_id"]
        asked.append(asks)
        return httpx.Response(503 if asks == unsure else 200)

    with pytest.raises(httpx.HTTPStatusError):
        await _client(answer).revoke(
            OauthRefreshTokenEncrypted.from_plain("r.refresh", _KEY)
        )
    assert asked == [_SERVICES_ID, _NATIVE_ID]


@pytest.mark.parametrize("another", [None, "r.another"])
async def test_apple_still_knows_them(another: str | None) -> None:
    """That is all that it says. It can replace the token that we have."""
    asked: list[dict[str, list[str]]] = []

    def answer(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == "https://appleid.apple.com/auth/token"
        asked.append(urllib.parse.parse_qs(request.content.decode()))
        return _token(refresh_token=another)

    token = await _client(answer).check_again(
        OauthRefreshTokenEncrypted.from_plain("r.refresh", _KEY)
    )

    [sent] = asked
    assert sent["grant_type"] == ["refresh_token"]
    assert sent["refresh_token"] == ["r.refresh"]
    _check_that_it_is_us(sent)
    assert (token and token.to_plain(_KEY)) == another


async def test_says_when_apple_does_not_know_them_any_more() -> None:
    """Which is not the same as something going wrong. That can be gone the next time."""
    token = OauthRefreshTokenEncrypted.from_plain("r.refresh", _KEY)
    with pytest.raises(OauthAccessRevokedError):
        await _client(
            lambda _: httpx.Response(400, json={"error": "invalid_grant"})
        ).check_again(token)
    with pytest.raises(httpx.HTTPStatusError):
        await _client(
            lambda _: httpx.Response(400, json={"error": "invalid_client"})
        ).check_again(token)
