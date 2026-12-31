"""Tests for what goes along with somebody to Google or Apple."""

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.common.system_url import SystemUrl
from octopon.core.users.oauth.redirect_state import OauthRedirectState

_SUCCESS = SystemUrl("https://app.example.com/success?invite=1")
_FAILURE = SystemUrl("https://app.example.com/failure")


def test_comes_back_as_it_went() -> None:
    """And no two are the same."""
    state = OauthRedirectState.new(_SUCCESS, _FAILURE)

    assert OauthRedirectState.from_signed(state.signed("secret"), "secret") == state
    assert state != OauthRedirectState.new(_SUCCESS, _FAILURE)


def test_only_one_of_ours_is_followed() -> None:
    """Not one that was changed, signed by somebody else, or not at all."""
    signed = OauthRedirectState.new(_SUCCESS, _FAILURE).signed("secret")
    payload, _, signature = signed.rpartition(".")
    theirs = OauthRedirectState.new(SystemUrl("https://example.org"), _FAILURE)
    their_payload = theirs.signed("another").rpartition(".")[0]

    for forged in (
        theirs.signed("another"),
        f"{their_payload}.{signature}",
        payload,
        f"{payload}.",
        f"{payload}.é",
        "",
    ):
        with pytest.raises(InputValidationError, match="not started here"):
            OauthRedirectState.from_signed(forged, "secret")
