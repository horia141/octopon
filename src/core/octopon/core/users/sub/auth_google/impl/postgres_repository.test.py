"""Tests for the ways to sign in with Google, in Postgres."""

import pytest
from octopon.core.archival_reason import OctoponArchivalReason
from octopon.core.testing.world import WITH_GOOGLE_APPLE, MakeWorld, World
from octopon.core.users.service.close_user_account import CloseUserAccountService
from octopon.core.users.sub.auth_google.root import (
    AuthGoogle,
    AuthGoogleNotFoundError,
    AuthGoogleRepository,
)
from octopon.core.users.sub.auth_google.subject_id import GoogleSubjectId
from octopon.core.users.testing.google import google_refresh_token, google_user_info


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


async def test_finds_those_of_everybody_whose_account_is_open(
    make_world: MakeWorld,
) -> None:
    """A closed one keeps its own, so that nobody else can sign up with it."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await world.sign_up_with_google(google_user_info())
        carol = await world.sign_up_with_google(
            google_user_info("google-2", "carol@example.com")
        )
        async with world.uow() as uow:
            await CloseUserAccountService().do_it(
                world.domain_context(), uow, bob, OctoponArchivalReason.USER
            )

        async with world.uow() as uow:
            auths = await uow.get(AuthGoogleRepository).find_all_auth()

    assert [auth.user.ref_id for auth in auths] == [carol]
