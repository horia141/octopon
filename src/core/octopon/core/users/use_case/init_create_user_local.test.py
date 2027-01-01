"""Tests for signing up with an email address and a password."""

import asyncio

import pytest
from jupiter.framework.errors import InputValidationError
from octopon.core.backend_blend import OctoponEmailVerificationStrategy
from octopon.core.common.email_address import EmailAddress
from octopon.core.common.timezone import Timezone
from octopon.core.testing.config import make_global_properties
from octopon.core.testing.world import AS_GUEST, DEFAULT_PASSWORD, MakeWorld, World
from octopon.core.users.name import UserName
from octopon.core.users.role import UserRole
from octopon.core.users.root import User, UserAlreadyExistsError
from octopon.core.users.sub.auth_local.password_new_plain import PasswordNewPlain
from octopon.core.users.sub.auth_local.password_plain import PasswordPlain
from octopon.core.users.sub.auth_local.root import AuthLocal
from octopon.core.users.sub.auth_local.sub.recovery_token.root import RecoveryToken
from octopon.core.users.sub.email_verification.root import EmailVerificationAttempt
from octopon.core.users.use_case.init_create_user_local import (
    InitCreateUserLocalArgs,
    InitCreateUserLocalResult,
    InitCreateUserLocalUseCase,
)


async def _sign_up(
    world: World, email: str = "bob@example.com", repeat: str = DEFAULT_PASSWORD
) -> InitCreateUserLocalResult:
    return await world.execute(
        InitCreateUserLocalUseCase,
        InitCreateUserLocalArgs(
            user_email_address=EmailAddress(email),
            user_name=UserName("Bob"),
            user_timezone=Timezone("Europe/Bucharest"),
            auth_password=PasswordNewPlain.from_raw(DEFAULT_PASSWORD),
            auth_password_repeat=PasswordNewPlain.from_raw(repeat),
        ),
        as_user=AS_GUEST,
    )


async def test_a_new_user_is_made_and_signed_in(world: World) -> None:
    """With a password and a recovery token, which are kept so that nobody can read them."""
    result = await _sign_up(world)

    user = result.new_user
    assert user.email_address == EmailAddress("bob@example.com")
    assert user.name == UserName("Bob")
    assert user.timezone == Timezone("Europe/Bucharest")
    assert world.verify_auth_token(result.auth_token_ext).user_ref_id == user.ref_id
    async with world.uow() as uow:
        assert await uow.get_for(User).load_by_id(user.ref_id) == user
        auth = await uow.get_for(AuthLocal).load_by_parent(user.ref_id)
        token = await uow.get_for(RecoveryToken).load_by_parent(auth.ref_id)
    assert auth.check_password_against(PasswordPlain(DEFAULT_PASSWORD))
    assert token.check_recovery_token(result.recovery_token)


@pytest.mark.parametrize("address", ["ada@example.com", "Ada@Example.com"])
async def test_an_address_that_somebody_has_is_refused(
    world: World, address: str
) -> None:
    """In capitals or not."""
    with pytest.raises(UserAlreadyExistsError):
        await _sign_up(world, address)


async def test_the_passwords_have_to_match(world: World) -> None:
    """The second is to catch a typo in the first. Then there is no user either."""
    with pytest.raises(InputValidationError, match="to match"):
        await _sign_up(world, repeat="a-Different-password-2")

    async with world.uow() as uow:
        assert len(await uow.get_for(User).find_all()) == 2


async def test_nobody_is_asked_for_a_code_unless_the_instance_verifies(
    world: World,
) -> None:
    """Then they are in at once."""
    assert (await _sign_up(world)).new_user.verified
    assert world.email_sender.sent == []


@pytest.mark.parametrize("is_down", [False, True])
async def test_a_new_user_gets_a_code_where_the_instance_verifies(
    make_world: MakeWorld, is_down: bool
) -> None:
    """If it can't be sent they still have their account, and can ask for another."""
    verifying = make_global_properties(
        email_verification_strategy=OctoponEmailVerificationStrategy.VERIFY
    )
    async with make_world(global_properties=verifying) as world:
        world.email_sender.is_down = is_down

        user = (await _sign_up(world)).new_user

        assert not user.verified
        async with world.uow() as uow:
            [attempt] = await uow.get_for(EmailVerificationAttempt).find_all(
                parent_ref_id=user.ref_id
            )
        assert attempt.email_sent != is_down
        assert len(world.email_sender.sent) == (0 if is_down else 1)


async def test_only_the_first_user_of_an_instance_is_its_admin(
    make_world: MakeWorld,
) -> None:
    """Also when several sign up at the same moment."""
    async with make_world(bare=True) as world:
        results = await asyncio.gather(
            *(
                _sign_up(world, f"{name}@example.com")
                for name in ("bob", "carol", "dan")
            )
        )
        late = await _sign_up(world, "erin@example.com")

    roles = [str(it.new_user.role.value) for it in results]
    assert sorted(roles) == ["admin", "standard", "standard"]
    assert late.new_user.role == UserRole.STANDARD
