"""Tests for connecting an account at Google to one that is there."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from octopon.core.common.system_url import SystemUrl
from octopon.core.testing.world import WITH_GOOGLE_APPLE, MakeWorld, World
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.service.load_auth_methods import LoadAuthMethodsService
from octopon.core.users.sub.auth_google.use_case.link import (
    LinkGoogleArgs,
    LinkGoogleUseCase,
)
from octopon.core.users.sub.auth_google.user_info import GoogleUserInfo
from octopon.core.users.testing.google import google_user_info
from octopon.core.users.use_case.close_account import (
    CloseAccountArgs,
    CloseAccountUseCase,
)

_READY = SystemUrl("https://app.example.com/ready")


async def _link(world: World, who: GoogleUserInfo) -> None:
    """The world's user said yes at Google."""
    world.google.who = who
    await world.execute(
        LinkGoogleUseCase, LinkGoogleArgs(code=OauthCode("a-code"), ready_url=_READY)
    )


async def _methods(world: World, user_ref_id: EntityId) -> list[UserAuthMethod]:
    async with world.uow() as uow:
        return await LoadAuthMethodsService().do_it(uow, user_ref_id)


async def test_they_can_sign_in_with_either_then(make_world: MakeWorld) -> None:
    """With whatever address they have there. How they signed up, and as who, stays."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        before = await world.user()
        who = google_user_info(email_address="ada@elsewhere.example.com", name="A.")

        await _link(world, who)

        assert world.google.exchanged == [("a-code", _READY)]
        assert await _methods(world, world.user_ref_id) == [
            UserAuthMethod.LOCAL,
            UserAuthMethod.GOOGLE,
        ]
        assert await world.user() == before
        assert await world.sign_up_with_google(who) == world.user_ref_id


async def test_there_is_only_one_of_theirs(make_world: MakeWorld) -> None:
    """They take the first one off, to connect another one."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        await _link(world, google_user_info("google-1"))

        with pytest.raises(
            InputValidationError, match="This Google account is connected"
        ):
            await _link(world, google_user_info("google-1"))
        with pytest.raises(InputValidationError, match="Another Google account"):
            await _link(world, google_user_info("google-2"))


async def test_it_belongs_to_one_user(make_world: MakeWorld) -> None:
    """Also once that one has closed their account."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = await world.sign_up_with_google(google_user_info())

        with pytest.raises(InputValidationError, match="Somebody else here"):
            await _link(world, google_user_info())
        await world.execute(CloseAccountUseCase, CloseAccountArgs(), as_user=bob)
        with pytest.raises(InputValidationError, match="Somebody else here"):
            await _link(world, google_user_info())

        assert await _methods(world, world.user_ref_id) == [UserAuthMethod.LOCAL]


async def test_it_takes_what_we_ask_again_with(make_world: MakeWorld) -> None:
    """Google gives that each time that somebody says yes."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        with pytest.raises(InputValidationError, match="try again"):
            await _link(world, google_user_info(refresh_token=None))


async def test_not_every_instance_has_google(world: World) -> None:
    """Then there is nothing to connect."""
    with pytest.raises(InputValidationError, match="Nobody signs in with Google"):
        await _link(world, google_user_info())
