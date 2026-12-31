"""Tests for the ways to sign in with Google, in Postgres."""

import pytest
from octopon.core.testing.world import World
from octopon.core.users.sub.auth_google.root import (
    AuthGoogle,
    AuthGoogleNotFoundError,
    AuthGoogleRepository,
)
from octopon.core.users.sub.auth_google.subject_id import GoogleSubjectId
from octopon.core.users.testing.google import google_refresh_token


async def test_is_found_by_what_google_calls_them(world: World) -> None:
    """Which is all that says whose it is."""
    async with world.uow() as uow:
        created = await uow.get_for(AuthGoogle).create(
            AuthGoogle.new_auth(
                world.domain_context(),
                user_ref_id=world.user_ref_id,
                subject_id=GoogleSubjectId("google-1"),
                refresh_token=google_refresh_token(),
            )
        )

    async with world.uow() as uow:
        auths = uow.get(AuthGoogleRepository)
        assert await auths.load_by_subject_id(GoogleSubjectId("google-1")) == created
        with pytest.raises(AuthGoogleNotFoundError):
            await auths.load_by_subject_id(GoogleSubjectId("google-2"))
