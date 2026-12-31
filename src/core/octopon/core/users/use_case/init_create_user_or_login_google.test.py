"""Tests for signing up or in with Google."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from jupiter.framework.errors import InputValidationError
from octopon.core.backend_blend import OctoponEmailVerificationStrategy
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.system_url import SystemUrl
from octopon.core.common.timezone import Timezone
from octopon.core.testing.config import make_global_properties
from octopon.core.testing.world import (
    AS_GUEST,
    WITH_GOOGLE_APPLE,
    MakeWorld,
    World,
)
from octopon.core.users.auth_method import UserAuthMethod
from octopon.core.users.name import UserName
from octopon.core.users.oauth.auth_code import OauthCode
from octopon.core.users.role import UserRole
from octopon.core.users.root import (
    User,
    UserAlreadyExistsButIsArchivedError,
    UserAlreadyExistsError,
)
from octopon.core.users.sub.auth_google.root import AuthGoogle
from octopon.core.users.sub.auth_google.subject_id import GoogleSubjectId
from octopon.core.users.sub.auth_google.user_info import GoogleUserInfo
from octopon.core.users.testing.google import REFRESH_TOKEN_KEY, google_user_info
from octopon.core.users.use_case.close_account import (
    CloseAccountArgs,
    CloseAccountUseCase,
)
from octopon.core.users.use_case.init_create_user_or_login_google import (
    InitCreateUserOrLoginGoogleArgs,
    InitCreateUserOrLoginGoogleResult,
    InitCreateUserOrLoginGoogleUseCase,
)

_READY = SystemUrl("https://app.example.com/ready")


async def _come_back(
    world: World, who: GoogleUserInfo
) -> InitCreateUserOrLoginGoogleResult:
    """Somebody said yes at Google."""
    world.google.who = who
    return await world.execute(
        InitCreateUserOrLoginGoogleUseCase,
        InitCreateUserOrLoginGoogleArgs(
            code=OauthCode("a-code"),
            ready_url=_READY,
            user_timezone=Timezone("Europe/Bucharest"),
        ),
        as_user=AS_GUEST,
    )


async def _refresh_token(world: World, user_ref_id: EntityId) -> str:
    async with world.uow() as uow:
        auth = await uow.get_for(AuthGoogle).load_by_parent(user_ref_id)
    assert auth.refresh_token is not None
    return auth.refresh_token.to_plain(REFRESH_TOKEN_KEY)


async def test_the_first_time_makes_an_account(make_world: MakeWorld) -> None:
    """With what Google says, and the timezone of the browser."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        result = await _come_back(world, google_user_info())

        user = result.user
        assert result.is_new
        assert world.google.exchanged == [("a-code", _READY)]
        assert user.email_address == EmailAddress("bob@example.com")
        assert user.name == UserName("Bob")
        assert user.timezone == Timezone("Europe/Bucharest")
        assert user.auth_sign_up_method == UserAuthMethod.GOOGLE
        assert user.role == UserRole.STANDARD
        assert world.verify_auth_token(result.auth_token_ext).user_ref_id == user.ref_id
        async with world.uow() as uow:
            auth = await uow.get_for(AuthGoogle).load_by_parent(user.ref_id)
        assert auth.subject_id == GoogleSubjectId("google-1")


async def test_after_that_it_is_the_same_account(make_world: MakeWorld) -> None:
    """Whatever they changed at Google. We keep the last token that it gave."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        first = await _come_back(world, google_user_info())
        again = await _come_back(
            world,
            google_user_info(
                email_address="ada@example.com",
                name="Robert",
                refresh_token="refresh-2",  # nosec B106
            ),
        )

        assert not again.is_new
        assert again.user == first.user
        assert await _refresh_token(world, first.user.ref_id) == "refresh-2"

        await _come_back(world, google_user_info(refresh_token=None))
        assert await _refresh_token(world, first.user.ref_id) == "refresh-2"


async def test_the_same_address_is_not_enough(make_world: MakeWorld) -> None:
    """They hear how to get into the account that has it, and nothing is made."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        with pytest.raises(
            InputValidationError,
            match="with your password instead. You can then connect Google on your account",
        ):
            await _come_back(world, google_user_info(email_address="Ada@example.com"))

        await _come_back(world, google_user_info())
        with pytest.raises(InputValidationError, match="with Google instead"):
            await _come_back(world, google_user_info("google-2"))
        # Google does not know that this one is theirs. So it is not for them to know.
        with pytest.raises(UserAlreadyExistsError):
            await _come_back(world, google_user_info("google-3", verified=False))

        async with world.uow() as uow:
            assert len(await uow.get_for(User).find_all()) == 3


async def test_a_closed_account_stays_closed(make_world: MakeWorld) -> None:
    """For who had it, and for whoever has the address at Google."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        bob = (await _come_back(world, google_user_info())).user
        await world.execute(CloseAccountUseCase, CloseAccountArgs(), as_user=bob.ref_id)

        for subject_id in ("google-1", "google-2"):
            with pytest.raises(UserAlreadyExistsButIsArchivedError):
                await _come_back(world, google_user_info(subject_id))


async def test_nobody_new_comes_without_a_token(make_world: MakeWorld) -> None:
    """We would have nothing to ask Google about them with."""
    async with make_world(global_properties=WITH_GOOGLE_APPLE) as world:
        with pytest.raises(InputValidationError, match="Please try again"):
            await _come_back(world, google_user_info(refresh_token=None))


async def test_a_code_is_only_for_an_address_that_google_did_not_verify(
    make_world: MakeWorld,
) -> None:
    """Where the instance verifies them."""
    verifying = make_global_properties(
        auth_provider=WITH_GOOGLE_APPLE.auth_provider,
        email_verification_strategy=OctoponEmailVerificationStrategy.VERIFY,
    )
    async with make_world(global_properties=verifying) as world:
        bob = await _come_back(world, google_user_info(verified=False))
        carol = await _come_back(
            world, google_user_info("google-2", "carol@example.com")
        )
        # The second time there is no other one.
        await _come_back(world, google_user_info(verified=False))

        assert not bob.user.verified
        assert carol.user.verified
        assert [str(address) for address, _ in world.email_sender.sent] == [
            "bob@example.com"
        ]


async def test_the_first_user_can_come_from_google(make_world: MakeWorld) -> None:
    """And looks after the instance then."""
    async with make_world(bare=True, global_properties=WITH_GOOGLE_APPLE) as world:
        assert (await _come_back(world, google_user_info())).user.role == UserRole.ADMIN


async def test_not_every_instance_has_google(world: World) -> None:
    """It says so before it asks Google anything."""
    with pytest.raises(InputValidationError, match="Nobody signs in with Google"):
        await _come_back(world, google_user_info())
    assert world.google.exchanged == []
