"""An email sender that keeps what it was asked to send, for tests to read."""

from dataclasses import dataclass, field

from octopon.core.common.email_address import EmailAddress
from octopon.core.users.sub.email_verification.email_sender import (
    EmailSender,
    EmailSendError,
)
from octopon.core.users.sub.email_verification.verification_code_plain import (
    VerificationCodePlain,
)


@dataclass
class RecordingEmailSender(EmailSender):
    """Sends nothing, and keeps each address and code. It fails while `is_down`."""

    sent: list[tuple[EmailAddress, VerificationCodePlain]] = field(default_factory=list)
    is_down: bool = False

    async def send_email(
        self,
        email_address: EmailAddress,
        verification_code: VerificationCodePlain,
    ) -> None:
        """Keep the verification code."""
        if self.is_down:
            raise EmailSendError("It is down")
        self.sent.append((email_address, verification_code))

    def last_code_to(self, email_address: EmailAddress) -> VerificationCodePlain:
        """The newest code that an address got."""
        return [code for to, code in self.sent if to == email_address][-1]
