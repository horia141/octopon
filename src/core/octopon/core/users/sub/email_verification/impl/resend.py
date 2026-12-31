"""Resend email sender for verification codes."""

import logging
from html import escape
from typing import Final

import httpx
from octopon.core.common.email_address import EmailAddress
from octopon.core.users.sub.email_verification.email_sender import (
    EmailSender,
    EmailSendError,
)
from octopon.core.users.sub.email_verification.root import EXPIRES_IN_MINS
from octopon.core.users.sub.email_verification.verification_code_plain import (
    VerificationCodePlain,
)

_RESEND_API_URL: Final[str] = "https://api.resend.com/emails"

LOGGER = logging.getLogger(__name__)


class ResendEmailSender(EmailSender):
    """Email sender backed by the Resend API."""

    _api_key: Final[str]
    _from_email: Final[str]
    _public_name: Final[str]

    def __init__(self, *, api_key: str, from_email: str, public_name: str) -> None:
        """Constructor. The emails are from `from_email`, which can have a name in it."""
        self._api_key = api_key
        self._from_email = from_email
        self._public_name = public_name

    async def send_email(
        self,
        email_address: EmailAddress,
        verification_code: VerificationCodePlain,
    ) -> None:
        """Send a verification email through Resend."""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    _RESEND_API_URL,
                    headers={"Authorization": f"Bearer {self._api_key}"},
                    json={
                        "from": self._from_email,
                        "to": [str(email_address)],
                        "subject": f"Verify your {self._public_name} email address",
                        "html": (
                            f"<p>Your {escape(self._public_name)} verification code is:</p>"
                            f"<p><strong>{escape(verification_code.code_raw)}</strong></p>"
                            f"<p>It works for {EXPIRES_IN_MINS} minutes.</p>"
                        ),
                    },
                )
        except httpx.HTTPError as err:
            raise EmailSendError("Resend could not be reached") from err

        if response.is_error:
            LOGGER.warning(
                "Resend rejected an email with status %s: %s",
                response.status_code,
                response.text,
            )
            raise EmailSendError(f"Resend answered {response.status_code}")
