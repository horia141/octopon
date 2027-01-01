"""Tests for what an instance is put together from."""

import pytest
from octopon.core.backend_blend import (
    OctoponAuthProvider,
    OctoponEmailVerificationStrategy,
    OctoponWebApiEmailSender,
)


def test_each_choice_is_what_the_config_calls_it() -> None:
    """And anything else is refused."""
    assert OctoponEmailVerificationStrategy("verify") == (
        OctoponEmailVerificationStrategy.VERIFY
    )
    assert OctoponAuthProvider("local-google-apple") == (
        OctoponAuthProvider.LOCAL_GOOGLE_APPLE
    )
    assert OctoponWebApiEmailSender("resend") == OctoponWebApiEmailSender.RESEND
    with pytest.raises(ValueError, match="maybe"):
        OctoponEmailVerificationStrategy("maybe")
