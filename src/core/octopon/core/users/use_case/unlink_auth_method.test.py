"""Tests for taking off a way to sign in."""

import asyncio
import logging

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from octopon.core.common.system_url import SystemUrl
from octopon.core.testing.world import WITH_GOOGLE_APPLE, MakeWorld, World
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.service.load_auth_methods import LoadAuthMethodsService
from octopon.core.users.sub.auth_apple.use_case.link import (
    LinkAppleArgs,
    LinkAppleUseCase,
)
from octopon.core.users.sub.auth_google.root import AuthGoogle
from octopon.core.users.sub.auth_google.subject_id import GoogleSubjectId
from octopon.core.users.sub.auth_google.use_case.link import (
    LinkGoogleArgs,
    LinkGoogleUseCase,
)
from octopon.core.users.sub.auth_local.password_new_plain import PasswordNewPlain
from octopon.core.users.sub.auth_local.use_case.add import (
    AddLocalAuthArgs,
    AddLocalAuthUseCase,
)
from octopon.core.users.testing.google import google_refresh_token, google_user_info
from octopon.core.users.use_case.unlink_auth_method import (
    UnlinkAuthMethodArgs,
    UnlinkAuthMethodUseCase,
)

_CODE = OauthCode("a-code")
_READY = SystemUrl("https://app.example.com/ready")
_LOCAL = UserAuthMethod.LOCAL
_GOOGLE = UserAuthMethod.GOOGLE
_APPLE = UserAuthMethod.APPLE


async def _connect(world: World, *methods: UserAuthMethod) -> None:
    """The world's user, who has a password, connects these too."""
    if _GOOGLE in methods:
        await world.execute(
            LinkGoogleUseCase, LinkGoogleArgs(code=_CODE, ready_url=_READY)
        )
    if _APPLE in methods:
        await world.execute(
            LinkAppleUseCase, LinkAppleArgs(code=_CODE, ready_url=_READY)
        )


async def _take_off(world: World, method: UserAuthMethod) -> None:
    await world.execute(
        UnlinkAuthMethodUseCase, UnlinkAuthMethodArgs(auth_method=method)
    )


async def _methods(
    world: World, user_ref_id: EntityId | None = None
) -> list[UserAuthMethod]:
    async with world.uow() as uow:
        return await LoadAuthMethodsService().do_it(
            uow, user_ref_id or world.user_ref_id
        )


@pytest.mark.parametrize("method", [_LOCAL, _GOOGLE, _APPLE])
async def test_the_others_stay(make_world: MakeWorld, method: UserAuthMethod) -> None:
    """And how they signed up does too, also if it is what they take off."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        await _connect(world, _GOOGLE, _APPLE)

        await _take_off(world, method)

        assert await _methods(world) == [
            it for it in (_LOCAL, _GOOGLE, _APPLE) if it != method
        ]
        assert (await world.user()).auth_sign_up_method == _LOCAL


async def test_a_password_can_be_added_again(make_world: MakeWorld) -> None:
    """Nothing of the first one is left, such as its recovery token."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        await _connect(world, _GOOGLE)
        await _take_off(world, _LOCAL)

        new = PasswordNewPlain("battery-staple-42")
        await world.execute(
            AddLocalAuthUseCase,
            AddLocalAuthArgs(new_password=new, new_password_repeat=new),
        )

        assert await _methods(world) == [_LOCAL, _GOOGLE]


async def test_an_account_elsewhere_is_free_then(make_world: MakeWorld) -> None:
    """Whoever comes with it is somebody new."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        await _connect(world, _GOOGLE)
        await _take_off(world, _GOOGLE)

        bob = await world.sign_up_with_google(google_user_info())

        assert bob != world.user_ref_id
        assert await _methods(world, bob) == [_GOOGLE]


async def test_what_we_have_from_apple_is_given_back(make_world: MakeWorld) -> None:
    """And only that: taking off another one says nothing to Apple."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        await _connect(world, _GOOGLE, _APPLE)

        await _take_off(world, _GOOGLE)
        assert world.apple.revoked == []
        await _take_off(world, _APPLE)
        assert world.apple.revoked == ["refresh-1"]


async def test_it_is_off_also_if_apple_cannot_be_reached(
    make_world: MakeWorld, caplog: pytest.LogCaptureFixture
) -> None:
    """The log says that it was not given back."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        await _connect(world, _APPLE)
        world.apple.is_down = True

        with caplog.at_level(logging.ERROR):
            await _take_off(world, _APPLE)

        assert await _methods(world) == [_LOCAL]
    assert "Could not revoke what we have from Apple" in caplog.text


async def test_the_last_one_stays(make_world: MakeWorld) -> None:
    """Also if two are taken off at the same moment."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        await _connect(world, _GOOGLE)

        results = await asyncio.gather(
            _take_off(world, _LOCAL), _take_off(world, _GOOGLE), return_exceptions=True
        )

        [refused] = [it for it in results if it is not None]
        assert isinstance(refused, InputValidationError)
        assert "the only way" in str(refused)
        assert len(await _methods(world)) == 1


async def test_what_does_not_work_here_does_not_count(world: World) -> None:
    """An instance that had Google can be without it. The password is then all that they have."""
    async with world.uow() as uow:
        await uow.get_for(AuthGoogle).create(
            AuthGoogle.new_auth(
                world.domain_context(),
                user_ref_id=world.user_ref_id,
                subject_id=GoogleSubjectId("google-1"),
                refresh_token=google_refresh_token(),
            )
        )

    with pytest.raises(InputValidationError, match="the only way"):
        await _take_off(world, _LOCAL)
    await _take_off(world, _GOOGLE)

    assert await _methods(world) == [_LOCAL]


async def test_they_have_to_have_it(world: World) -> None:
    """Such as when they took it off on another page."""
    with pytest.raises(InputValidationError, match="do not sign in with that"):
        await _take_off(world, _GOOGLE)
