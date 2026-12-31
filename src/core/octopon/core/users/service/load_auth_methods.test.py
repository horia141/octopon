"""Tests for what a user can sign in with."""

from octopon.core.testing.world import World
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.service.load_auth_methods import LoadAuthMethodsService
from octopon.core.users.sub.auth_apple.root import AuthApple
from octopon.core.users.sub.auth_apple.subject_id import AppleSubjectId
from octopon.core.users.sub.auth_google.root import AuthGoogle
from octopon.core.users.sub.auth_google.subject_id import GoogleSubjectId
from octopon.core.users.testing.apple import apple_refresh_token
from octopon.core.users.testing.google import google_refresh_token


async def test_has_what_there_is(world: World) -> None:
    """Which can be more than how they signed up."""
    async with world.uow() as uow:
        assert await LoadAuthMethodsService().do_it(uow, world.user_ref_id) == [
            UserAuthMethod.LOCAL
        ]
        await uow.get_for(AuthApple).create(
            AuthApple.new_auth(
                world.domain_context(),
                user_ref_id=world.user_ref_id,
                subject_id=AppleSubjectId("apple-1"),
                refresh_token=apple_refresh_token(),
            )
        )
        await uow.get_for(AuthGoogle).create(
            AuthGoogle.new_auth(
                world.domain_context(),
                user_ref_id=world.user_ref_id,
                subject_id=GoogleSubjectId("google-1"),
                refresh_token=google_refresh_token(),
            )
        )
        assert await LoadAuthMethodsService().do_it(uow, world.user_ref_id) == [
            UserAuthMethod.LOCAL,
            UserAuthMethod.GOOGLE,
            UserAuthMethod.APPLE,
        ]
