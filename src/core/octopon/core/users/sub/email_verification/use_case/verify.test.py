"""Tests for verifying an email address with the code sent to it."""

import pytest
from jupiter.framework.auth.auth_token import InvalidAuthTokenError
from jupiter.framework.base.entity_id import EntityId
from octopon.core.backend_blend import OctoponEmailVerificationStrategy
from octopon.core.common.email_address import EmailAddress
from octopon.core.env import Env
from octopon.core.testing.config import make_global_properties
from octopon.core.testing.world import AS_GUEST, MakeWorld, World
from octopon.core.users.root import User, UserEmailAlreadyVerifiedError
from octopon.core.users.sub.email_verification.root import (
    EXPIRES_IN_MINS,
    MAX_RETRIES,
    NoActiveEmailVerificationAttemptError,
)
from octopon.core.users.sub.email_verification.use_case.create import (
    CreateEmailVerificationAttemptArgs,
    CreateEmailVerificationAttemptUseCase,
)
from octopon.core.users.sub.email_verification.use_case.verify import (
    VerifyEmailVerificationAttemptArgs,
    VerifyEmailVerificationAttemptResult,
    VerifyEmailVerificationAttemptUseCase,
)
from octopon.core.users.sub.email_verification.verification_code_plain import (
    VerificationCodePlain,
)

# Not a local instance, where everybody gets the same code.
_VERIFYING = make_global_properties(
    env=Env.STAGING,
    email_verification_strategy=OctoponEmailVerificationStrategy.VERIFY,
)
_BOB = EmailAddress("bob@example.com")
_CAROL = EmailAddress("carol@example.com")


async def _verify(
    world: World, user_ref_id: EntityId, code: VerificationCodePlain
) -> VerifyEmailVerificationAttemptResult:
    return await world.execute(
        VerifyEmailVerificationAttemptUseCase,
        VerifyEmailVerificationAttemptArgs(code=code),
        as_user=user_ref_id,
    )


def _wrong(code: VerificationCodePlain) -> VerificationCodePlain:
    return VerificationCodePlain("000000" if code.code_raw != "000000" else "111111")


async def _is_verified(world: World, user_ref_id: EntityId) -> bool:
    async with world.uow() as uow:
        return (await uow.get_for(User).load_by_id(user_ref_id)).verified


async def test_the_code_sent_verifies_the_user(make_world: MakeWorld) -> None:
    """And there is nothing left to do."""
    async with make_world(global_properties=_VERIFYING) as world:
        bob = await world.sign_up(_BOB, verify=False)

        result = await _verify(world, bob, world.email_sender.last_code_to(_BOB))

        assert (result.verified, result.needs_new_code) == (True, False)
        assert await _is_verified(world, bob)
        with pytest.raises(UserEmailAlreadyVerifiedError):
            await _verify(world, bob, world.email_sender.last_code_to(_BOB))


async def test_a_wrong_code_counts_until_the_tries_run_out(
    make_world: MakeWorld,
) -> None:
    """Then the user can ask for a new code, and the old attempt takes no more."""
    async with make_world(global_properties=_VERIFYING) as world:
        bob = await world.sign_up(_BOB, verify=False)
        code = world.email_sender.last_code_to(_BOB)

        for _ in range(MAX_RETRIES - 1):
            result = await _verify(world, bob, _wrong(code))
            assert (result.verified, result.needs_new_code) == (False, False)
        last = await _verify(world, bob, _wrong(code))

        assert (last.verified, last.needs_new_code) == (False, True)
        with pytest.raises(NoActiveEmailVerificationAttemptError):
            await _verify(world, bob, code)
        assert not await _is_verified(world, bob)


async def test_an_expired_code_verifies_nothing(make_world: MakeWorld) -> None:
    """The user asks for a new one."""
    async with make_world(global_properties=_VERIFYING) as world:
        bob = await world.sign_up(_BOB, verify=False)
        world.time.advance(minutes=EXPIRES_IN_MINS)

        with pytest.raises(NoActiveEmailVerificationAttemptError):
            await _verify(world, bob, world.email_sender.last_code_to(_BOB))


async def test_the_newest_code_is_the_one_checked(make_world: MakeWorld) -> None:
    """Asking for a new code moves on from the old one."""
    async with make_world(global_properties=_VERIFYING) as world:
        bob = await world.sign_up(_BOB, verify=False)
        world.time.advance(minutes=1)
        await world.execute(
            CreateEmailVerificationAttemptUseCase,
            CreateEmailVerificationAttemptArgs(),
            as_user=bob,
        )

        result = await _verify(world, bob, world.email_sender.last_code_to(_BOB))

        assert result.verified


async def test_a_code_verifies_only_the_user_signed_in(
    make_world: MakeWorld,
) -> None:
    """Carol's session can't use Bob's code: it checks Carol's attempts."""
    async with make_world(global_properties=_VERIFYING) as world:
        bob = await world.sign_up(_BOB, verify=False)
        carol = await world.sign_up(_CAROL, verify=False)

        result = await _verify(world, carol, world.email_sender.last_code_to(_BOB))

        assert not result.verified
        assert not await _is_verified(world, bob)


async def test_without_a_session_nothing_is_verified(make_world: MakeWorld) -> None:
    """Nobody can try codes for whoever they name."""
    async with make_world(global_properties=_VERIFYING) as world:
        await world.sign_up(_BOB, verify=False)

        with pytest.raises(InvalidAuthTokenError):
            await world.execute(
                VerifyEmailVerificationAttemptUseCase,
                VerifyEmailVerificationAttemptArgs(
                    code=world.email_sender.last_code_to(_BOB)
                ),
                as_user=AS_GUEST,
            )
