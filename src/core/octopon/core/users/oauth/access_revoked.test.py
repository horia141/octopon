"""Tests for the error for somebody at Google or Apple whom we can no longer ask about."""

import httpx
import pytest
from octopon.core.users.oauth.access_revoked import OauthAccessRevokedError


@pytest.mark.parametrize(
    ("response", "expected"),
    [
        (httpx.Response(400, json={"error": "invalid_grant"}), True),
        # That is about us, and not about them.
        (httpx.Response(401, json={"error": "invalid_client"}), False),
        (httpx.Response(400, json=["invalid_grant"]), False),
        (httpx.Response(503, text="<html>"), False),
        (httpx.Response(200, json={"error": "invalid_grant"}), False),
    ],
)
def test_only_one_answer_says_so(response: httpx.Response, expected: bool) -> None:
    """With any other we ask again tomorrow."""
    assert OauthAccessRevokedError.is_said_by(response) == expected
