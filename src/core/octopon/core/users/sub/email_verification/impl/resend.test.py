"""Tests for the Resend email sender."""

import asyncio
import json

import httpx
import pytest
from octopon.core.common.email_address import EmailAddress
from octopon.core.users.sub.email_verification.email_sender import EmailSendError
from octopon.core.users.sub.email_verification.impl.resend import ResendEmailSender
from octopon.core.users.sub.email_verification.verification_code_plain import (
    VerificationCodePlain,
)


def _send(
    monkeypatch: pytest.MonkeyPatch, answer: httpx.Response | Exception
) -> httpx.Request:
    """Send a code to a Resend that answers this, and return what it was asked."""
    asked: list[httpx.Request] = []

    async def handle(_: httpx.AsyncHTTPTransport, request: httpx.Request) -> object:
        asked.append(request)
        if isinstance(answer, Exception):
            raise answer
        return answer

    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", handle)
    for name in ("HTTPS_PROXY", "https_proxy", "ALL_PROXY", "all_proxy"):
        monkeypatch.delenv(name, raising=False)
    sender = ResendEmailSender(
        api_key="a-key", from_email="Us <us@example.com>", public_name="The Product"
    )
    asyncio.run(
        sender.send_email(
            EmailAddress("ada@example.com"), VerificationCodePlain("12<456")
        )
    )
    return asked[0]


def test_a_verification_email_carries_the_code(monkeypatch: pytest.MonkeyPatch) -> None:
    """With whatever was typed in it as text, and not as HTML."""
    request = _send(monkeypatch, httpx.Response(200))

    assert str(request.url) == "https://api.resend.com/emails"
    assert request.headers["Authorization"] == "Bearer a-key"
    email = json.loads(request.content)
    assert email["from"] == "Us <us@example.com>"
    assert email["to"] == ["ada@example.com"]
    assert email["subject"] == "Verify your The Product email address"
    assert "<strong>12&lt;456</strong>" in email["html"]
    assert "15 minutes" in email["html"]


@pytest.mark.parametrize(
    ("answer", "message"),
    [
        (httpx.Response(422, text="no"), "answered 422"),
        (httpx.ConnectTimeout("too slow"), "could not be reached"),
    ],
)
def test_an_email_that_is_not_sent_is_an_error(
    monkeypatch: pytest.MonkeyPatch, answer: httpx.Response | Exception, message: str
) -> None:
    """Whether Resend refused it or was not there."""
    with pytest.raises(EmailSendError, match=message):
        _send(monkeypatch, answer)
