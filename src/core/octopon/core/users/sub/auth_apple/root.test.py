"""Tests for how a user signs in with Apple."""

from jupiter.framework.base.entity_id import EntityId
from octopon.core.testing.config import make_domain_context
from octopon.core.users.sub.auth_apple.root import AuthApple
from octopon.core.users.sub.auth_apple.subject_id import AppleSubjectId
from octopon.core.users.testing.apple import apple_refresh_token


def test_signing_in_again_only_renews_the_token() -> None:
    """It stays of the same user, and the same account at Apple."""
    ctx = make_domain_context()
    auth = AuthApple.new_auth(
        ctx,
        user_ref_id=EntityId("7"),
        subject_id=AppleSubjectId("apple-1"),
        refresh_token=apple_refresh_token("first"),
    )
    second = apple_refresh_token("second")

    renewed = auth.renew(ctx, second)

    assert renewed.refresh_token == second
    assert renewed.user.ref_id == EntityId("7")
    assert renewed.subject_id == AppleSubjectId("apple-1")


def test_what_was_given_back_is_gone() -> None:
    """The account at Apple stays theirs."""
    ctx = make_domain_context()
    auth = AuthApple.new_auth(
        ctx,
        user_ref_id=EntityId("7"),
        subject_id=AppleSubjectId("apple-1"),
        refresh_token=apple_refresh_token(),
    )

    revoked = auth.revoked(ctx)

    assert revoked.refresh_token is None
    assert revoked.subject_id == AppleSubjectId("apple-1")
