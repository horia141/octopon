"""What goes along with somebody to Google or Apple, and comes back with them."""

import base64
import hashlib
import hmac
import json
import secrets
from dataclasses import dataclass
from typing import Final

from jupiter.framework.errors import InputValidationError
from octopon.core.common.system_url import SystemUrl

_KEY_PURPOSE: Final[bytes] = b"octopon/oauth-redirect-state/v1"


@dataclass(frozen=True)
class OauthRedirectState:
    """What goes along with somebody to Google or Apple, and comes back with them.

    It says where they go once they are back. Anybody can write one, and with it they get the
    code that somebody else came back with. So it is signed, and only one of ours is followed.
    """

    nonce: str
    callback_success_url: SystemUrl
    callback_failure_url: SystemUrl

    @staticmethod
    def new(
        callback_success_url: SystemUrl, callback_failure_url: SystemUrl
    ) -> "OauthRedirectState":
        """One that nobody can guess."""
        return OauthRedirectState(
            nonce=secrets.token_urlsafe(16),
            callback_success_url=callback_success_url,
            callback_failure_url=callback_failure_url,
        )

    def signed(self, secret: str) -> str:
        """This, as text that can only be made with the secret."""
        payload = base64.urlsafe_b64encode(
            json.dumps(
                [
                    self.nonce,
                    self.callback_success_url.the_url,
                    self.callback_failure_url.the_url,
                ]
            ).encode()
        ).decode()
        return f"{payload}.{_signature(payload, secret)}"

    @staticmethod
    def from_signed(state: str, secret: str) -> "OauthRedirectState":
        """What this text says, if it was signed with the secret."""
        payload, _, signature = state.rpartition(".")
        # As bytes, since only those can have something else than ASCII in them.
        if not hmac.compare_digest(
            signature.encode(), _signature(payload, secret).encode()
        ):
            raise InputValidationError("This way to sign in was not started here")
        nonce, success, failure = json.loads(base64.urlsafe_b64decode(payload))
        return OauthRedirectState(nonce, SystemUrl(success), SystemUrl(failure))


def _signature(payload: str, secret: str) -> str:
    # A key of its own, so that what is signed says nothing about the secret.
    key = hmac.digest(secret.encode(), _KEY_PURPOSE, hashlib.sha256)
    return hmac.new(key, payload.encode(), hashlib.sha256).hexdigest()
