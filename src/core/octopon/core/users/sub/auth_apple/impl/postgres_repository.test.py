"""Tests for the ways to sign in with Apple, in Postgres."""

import pytest
from octopon.core.testing.world import World
from octopon.core.users.sub.auth_apple.root import (
    AuthApple,
    AuthAppleNotFoundError,
    AuthAppleRepository,
)
from octopon.core.users.sub.auth_apple.subject_id import AppleSubjectId
from octopon.core.users.testing.apple import apple_refresh_token


async def test_is_found_by_what_apple_calls_them(world: World) -> None:
    """Which is all that says whose it is."""
    async with world.uow() as uow:
        created = await uow.get_for(AuthApple).create(
            AuthApple.new_auth(
                world.domain_context(),
                user_ref_id=world.user_ref_id,
                subject_id=AppleSubjectId("apple-1"),
                refresh_token=apple_refresh_token(),
            )
        )

    async with world.uow() as uow:
        auths = uow.get(AuthAppleRepository)
        assert await auths.load_by_subject_id(AppleSubjectId("apple-1")) == created
        with pytest.raises(AuthAppleNotFoundError):
            await auths.load_by_subject_id(AppleSubjectId("apple-2"))
