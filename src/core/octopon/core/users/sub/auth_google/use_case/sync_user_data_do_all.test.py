"""Tests for taking over what people changed at Google."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.system_url import SystemUrl
from octopon.core.testing.world import WITH_GOOGLE_APPLE, MakeWorld, World
from octopon.core.users.name import UserName
from octopon.core.users.oauth.access_revoked import OauthAccessRevokedError
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.oauth.refresh_token_encrypted import OauthRefreshTokenEncrypted
from octopon.core.users.root import User
from octopon.core.users.sub.auth_google.root import AuthGoogle
from octopon.core.users.sub.auth_google.use_case.link import (
    LinkGoogleArgs,
    LinkGoogleUseCase,
)
from octopon.core.users.sub.auth_google.use_case.sync_user_data_do_all import (
    SyncGoogleUserDataDoAllArgs,
    SyncGoogleUserDataDoAllUseCase,
)
from octopon.core.users.sub.auth_google.user_info import GoogleUserInfo
from octopon.core.users.testing.google import google_user_info


async def _sync(world: World) -> None:
    await world.execute(SyncGoogleUserDataDoAllUseCase, SyncGoogleUserDataDoAllArgs())


async def _user(world: World, ref_id: EntityId) -> User:
    async with world.uow() as uow:
        return await uow.get_for(User).load_by_id(ref_id)


async def _token(world: World, ref_id: EntityId) -> OauthRefreshTokenEncrypted | None:
    async with world.uow() as uow:
        return (await uow.get_for(AuthGoogle).load_by_parent(ref_id)).refresh_token


async def test_who_signed_up_with_google_is_called_as_they_are_there(
    make_world: MakeWorld,
) -> None:
    """Also if they changed it here. They sign in as before."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await world.sign_up_with_google(google_user_info())
        by_now = google_user_info(
            email_address="robert@example.com", name="Robert", refresh_token=None
        )
        world.google.by_now["refresh-1"] = by_now

        await _sync(world)

        user = await _user(world, bob)
        assert user.name == UserName("Robert")
        assert user.email_address == EmailAddress("robert@example.com")
        assert await _token(world, bob) is not None
        assert await world.sign_up_with_google(by_now) == bob


async def test_an_address_that_google_did_not_verify_is_not_taken_over(
    make_world: MakeWorld,
) -> None:
    """It could be that of somebody else, who may have an invite."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await world.sign_up_with_google(google_user_info())
        world.google.by_now["refresh-1"] = google_user_info(
            email_address="ceo@example.com", name="Robert", verified=False
        )

        await _sync(world)

        user = await _user(world, bob)
        assert user.name == UserName("Robert")
        assert user.email_address == EmailAddress("bob@example.com")


async def test_nothing_is_saved_if_nothing_changed(make_world: MakeWorld) -> None:
    """The user is as they were, and has no new version."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await world.sign_up_with_google(google_user_info())
        before = await _user(world, bob)
        world.google.by_now["refresh-1"] = google_user_info(refresh_token=None)
        world.time.advance(days=1)

        await _sync(world)

        after = await _user(world, bob)
        assert after.version == before.version
        assert after.last_modified_time == before.last_modified_time


async def test_who_only_connected_google_stays_who_they_are(
    make_world: MakeWorld,
) -> None:
    """Their address is what they sign in with next to their password."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        await world.execute(
            LinkGoogleUseCase,
            LinkGoogleArgs(
                code=OauthCode("a-code"),
                ready_url=SystemUrl("https://app.example.com/ready"),
            ),
        )
        before = await world.user()
        world.google.by_now["refresh-1"] = google_user_info(name="Robert")

        await _sync(world)

        assert await world.user() == before


async def test_an_address_that_somebody_has_already_is_not_taken_over(
    make_world: MakeWorld, caplog: pytest.LogCaptureFixture
) -> None:
    """The others go on, and the log says who did not."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await world.sign_up_with_google(google_user_info())
        carol = await world.sign_up_with_google(
            google_user_info("google-2", "carol@example.com", refresh_token="refresh-2")
        )
        world.google.by_now = {
            "refresh-1": google_user_info(email_address="carol@example.com"),
            "refresh-2": google_user_info("google-2", "carol@example.com", name="C."),
        }

        await _sync(world)

        assert (await _user(world, bob)).email_address == EmailAddress(
            "bob@example.com"
        )
        assert (await _user(world, carol)).name == UserName("C.")
    assert f"Could not ask Google about the user {bob}" in caplog.text


async def test_a_token_that_replaces_ours_is_kept(make_world: MakeWorld) -> None:
    """To ask with the next time."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await world.sign_up_with_google(google_user_info())
        by_now = google_user_info(refresh_token="another")
        world.google.by_now["refresh-1"] = by_now

        await _sync(world)

        assert await _token(world, bob) == by_now.refresh_token


async def test_who_took_our_access_away_is_not_asked_about_until_they_sign_in(
    make_world: MakeWorld, caplog: pytest.LogCaptureFixture
) -> None:
    """Which they still can, and which gives it again."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        who = google_user_info()
        bob = await world.sign_up_with_google(who)
        world.google.by_now["refresh-1"] = OauthAccessRevokedError()

        await _sync(world)
        assert await _token(world, bob) is None

        # Asking now would fail, as nobody has said what the answer is.
        world.google.by_now = {}
        await _sync(world)
        assert "Could not ask" not in caplog.text

        assert await world.sign_up_with_google(who) == bob
        assert await _token(world, bob) == who.refresh_token


async def test_who_signs_in_meanwhile_keeps_their_new_token(
    make_world: MakeWorld, monkeypatch: pytest.MonkeyPatch
) -> None:
    """What Google said was about the one before."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await world.sign_up_with_google(google_user_info())
        who = google_user_info(refresh_token="refresh-2")

        async def sign_in_and_refuse(
            refresh_token: OauthRefreshTokenEncrypted,
        ) -> GoogleUserInfo:
            await world.sign_up_with_google(who)
            raise OauthAccessRevokedError

        monkeypatch.setattr(world.google, "get_user_info_again", sign_in_and_refuse)
        await _sync(world)

        assert await _token(world, bob) == who.refresh_token


async def test_nobody_is_asked_about_where_they_cannot_sign_in_with_it(
    world: World, caplog: pytest.LogCaptureFixture
) -> None:
    """The log says so, as the program runs there too."""
    caplog.set_level("INFO")

    await _sync(world)

    assert "Nobody signs in with Google here" in caplog.text
