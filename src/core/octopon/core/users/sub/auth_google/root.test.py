"""Tests for how a user signs in with Google."""

from jupiter.framework.base.entity_id import EntityId
from octopon.core.testing.config import make_domain_context
from octopon.core.users.sub.auth_google.root import AuthGoogle
from octopon.core.users.sub.auth_google.subject_id import GoogleSubjectId
from octopon.core.users.testing.google import google_refresh_token


def test_signing_in_again_only_renews_the_token() -> None:
    """It stays of the same user, and the same account at Google."""
    ctx = make_domain_context()
    auth = AuthGoogle.new_auth(
        ctx,
        user_ref_id=EntityId("7"),
        subject_id=GoogleSubjectId("google-1"),
        refresh_token=google_refresh_token("first"),
    )
    second = google_refresh_token("second")

    renewed = auth.renew(ctx, second)

    assert renewed.refresh_token == second
    assert renewed.user.ref_id == EntityId("7")
    assert renewed.subject_id == GoogleSubjectId("google-1")
