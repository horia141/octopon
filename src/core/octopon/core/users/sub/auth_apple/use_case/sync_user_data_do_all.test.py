"""Tests for checking that Apple still knows those who sign in with it."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from octopon.core.testing.world import WITH_GOOGLE_APPLE, MakeWorld, World
from octopon.core.users.oauth.access_revoked import OauthAccessRevokedError
from octopon.core.users.oauth.refresh_token_encrypted import OauthRefreshTokenEncrypted
from octopon.core.users.root import User
from octopon.core.users.sub.auth_apple.root import AuthApple
from octopon.core.users.sub.auth_apple.use_case.sync_user_data_do_all import (
    SyncAppleUserDataDoAllArgs,
    SyncAppleUserDataDoAllUseCase,
)
from octopon.core.users.testing.apple import apple_refresh_token, apple_user_info


async def _sync(world: World) -> None:
    await world.execute(SyncAppleUserDataDoAllUseCase, SyncAppleUserDataDoAllArgs())


async def _user(world: World, ref_id: EntityId) -> User:
    async with world.uow() as uow:
        return await uow.get_for(User).load_by_id(ref_id)


async def _token(world: World, ref_id: EntityId) -> OauthRefreshTokenEncrypted | None:
    async with world.uow() as uow:
        return (await uow.get_for(AuthApple).load_by_parent(ref_id)).refresh_token


async def test_nothing_changes_while_apple_still_knows_them(
    make_world: MakeWorld,
) -> None:
    """It says nothing about who they are by now."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await world.sign_up_with_apple(apple_user_info())
        before = await _user(world, bob), await _token(world, bob)
        world.apple.by_now["refresh-1"] = None

        await _sync(world)

        assert (await _user(world, bob), await _token(world, bob)) == before


async def test_one_that_fails_does_not_keep_the_others(
    make_world: MakeWorld, caplog: pytest.LogCaptureFixture
) -> None:
    """The log says who it was. We still have what we had, and ask again tomorrow."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await world.sign_up_with_apple(apple_user_info())
        carol = await world.sign_up_with_apple(
            apple_user_info("apple-2", "carol@example.com", refresh_token="refresh-2")
        )
        another = apple_refresh_token("another")
        world.apple.by_now = {"refresh-1": Exception("no"), "refresh-2": another}

        await _sync(world)

        assert await _token(world, bob) is not None
        assert await _token(world, carol) == another
    assert f"Could not ask Apple about the user {bob}" in caplog.text


async def test_who_took_our_access_away_is_not_asked_about_until_they_sign_in(
    make_world: MakeWorld, caplog: pytest.LogCaptureFixture
) -> None:
    """Which they still can, and which gives it again."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        who = apple_user_info()
        bob = await world.sign_up_with_apple(who)
        world.apple.by_now["refresh-1"] = OauthAccessRevokedError()

        await _sync(world)
        assert await _token(world, bob) is None

        # Asking now would fail, as nobody has said what the answer is.
        world.apple.by_now = {}
        await _sync(world)
        assert "Could not ask" not in caplog.text

        assert await world.sign_up_with_apple(who) == bob
        assert await _token(world, bob) == who.refresh_token


async def test_who_signs_in_meanwhile_keeps_their_new_token(
    make_world: MakeWorld, monkeypatch: pytest.MonkeyPatch
) -> None:
    """What Apple said was about the one before."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await world.sign_up_with_apple(apple_user_info())
        who = apple_user_info(refresh_token="refresh-2")

        async def sign_in_and_refuse(
            refresh_token: OauthRefreshTokenEncrypted,
        ) -> OauthRefreshTokenEncrypted | None:
            await world.sign_up_with_apple(who)
            raise OauthAccessRevokedError

        monkeypatch.setattr(world.apple, "check_again", sign_in_and_refuse)
        await _sync(world)

        assert await _token(world, bob) == who.refresh_token


async def test_nobody_is_asked_about_where_they_cannot_sign_in_with_it(
    world: World, caplog: pytest.LogCaptureFixture
) -> None:
    """The log says so, as the program runs there too."""
    caplog.set_level("INFO")

    await _sync(world)

    assert "Nobody signs in with Apple here" in caplog.text
