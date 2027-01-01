"""The error for somebody at Google or Apple whom we can no longer ask about."""

import httpx


class OauthAccessRevokedError(Exception):
    """Error raised when Google or Apple no longer takes the token that we have for somebody.

    Usually they took our access away there. It comes back once they sign in again.
    """

    @staticmethod
    def is_said_by(response: httpx.Response) -> bool:
        """Whether that is what an answer says. Any other error can be gone the next time."""
        try:
            answer = response.json()
        except ValueError:
            return False
        return (
            response.is_error
            and isinstance(answer, dict)
            and answer.get("error") == "invalid_grant"
        )
