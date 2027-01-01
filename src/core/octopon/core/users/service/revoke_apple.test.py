"""Tests for giving back what we have from Apple."""

import dataclasses
import logging

import pytest
from jupiter.framework.base.entity_id import EntityId
from octopon.core.testing.world import WITH_GOOGLE_APPLE, MakeWorld, World
from octopon.core.users.oauth.refresh_token_encrypted import OauthRefreshTokenEncrypted
from octopon.core.users.service.revoke_apple import RevokeAppleService
from octopon.core.users.sub.auth_apple.root import AuthApple
from octopon.core.users.testing.apple import apple_user_info


async def _token(
    world: World, user_ref_id: EntityId
) -> OauthRefreshTokenEncrypted | None:
    async with world.uow() as uow:
        return (await uow.get_for(AuthApple).load_by_parent(user_ref_id)).refresh_token


async def test_it_is_given_back_once(make_world: MakeWorld) -> None:
    """After that there is nothing left to give."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await world.sign_up_with_apple(apple_user_info())

        for _ in range(2):
            await RevokeAppleService(world.ports).do_it(world.domain_context(), bob)

        assert world.apple.revoked == ["refresh-1"]
        assert await _token(world, bob) is None


async def test_who_never_used_apple_has_nothing_there(world: World) -> None:
    """So Apple is not asked."""
    await RevokeAppleService(world.ports).do_it(
        world.domain_context(), world.user_ref_id
    )

    assert world.apple.revoked == []


@pytest.mark.parametrize("has_client", [True, False])
async def test_if_it_fails_we_still_have_it(
    make_world: MakeWorld, caplog: pytest.LogCaptureFixture, has_client: bool
) -> None:
    """To try again with. It is in the log, and whoever closes their account goes on."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await world.sign_up_with_apple(apple_user_info())
        world.apple.is_down = True
        ports = world.ports
        if not has_client:
            ports = dataclasses.replace(ports, apple_oauth_client=None)

        with caplog.at_level(logging.ERROR):
            await RevokeAppleService(ports).do_it(world.domain_context(), bob)

        assert await _token(world, bob) is not None
    assert "Could not revoke what we have from Apple" in caplog.text
