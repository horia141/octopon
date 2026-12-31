"""What sends the codes that verify an email address."""

from abc import ABC, abstractmethod

from octopon.core.common.email_address import EmailAddress
from octopon.core.users.sub.email_verification.verification_code_plain import (
    VerificationCodePlain,
)


class EmailSendError(Exception):
    """Error raised when sending an email fails."""


class EmailSender(ABC):
    """Sends the codes that verify an email address."""

    @abstractmethod
    async def send_email(
        self,
        email_address: EmailAddress,
        verification_code: VerificationCodePlain,
    ) -> None:
        """Send a verification email to the given address, or raise `EmailSendError`."""
