"""Tests for asking for a new email verification code."""

import pytest
from jupiter.framework.auth.auth_token import InvalidAuthTokenError
from octopon.core.backend_blend import OctoponEmailVerificationStrategy
from octopon.core.common.email_address import EmailAddress
from octopon.core.env import Env
from octopon.core.testing.config import make_global_properties
from octopon.core.testing.world import AS_GUEST, MakeWorld, World
from octopon.core.users.root import UserEmailAlreadyVerifiedError
from octopon.core.users.sub.email_verification.root import EmailVerificationAttempt
from octopon.core.users.sub.email_verification.use_case.create import (
    CreateEmailVerificationAttemptArgs,
    CreateEmailVerificationAttemptUseCase,
)

# Not a local instance, where everybody gets the same code.
_VERIFYING = make_global_properties(
    env=Env.STAGING,
    email_verification_strategy=OctoponEmailVerificationStrategy.VERIFY,
)
_BOB = EmailAddress("bob@example.com")
_CAROL = EmailAddress("carol@example.com")


async def test_a_new_code_is_emailed_to_the_user_signed_in(
    make_world: MakeWorld,
) -> None:
    """With the session signing up gave them: the address is not verified yet."""
    async with make_world(global_properties=_VERIFYING) as world:
        bob = await world.sign_up(_BOB, verify=False)
        carol = await world.sign_up(_CAROL, verify=False)
        world.time.advance(minutes=1)

        await world.execute(
            CreateEmailVerificationAttemptUseCase,
            CreateEmailVerificationAttemptArgs(),
            as_user=bob,
        )

        async with world.uow() as uow:
            bobs = await uow.get_for(EmailVerificationAttempt).find_all(
                parent_ref_id=bob
            )
            carols = await uow.get_for(EmailVerificationAttempt).find_all(
                parent_ref_id=carol
            )
        assert (len(bobs), len(carols)) == (2, 1)
        newest = max(bobs, key=lambda a: a.created_time)
        assert newest.code.check_against(world.email_sender.last_code_to(_BOB))


async def test_without_a_session_there_is_no_one_to_send_to(
    make_world: MakeWorld,
) -> None:
    """Nobody can have codes sent to whoever they name."""
    async with make_world(global_properties=_VERIFYING) as world:
        await world.sign_up(_BOB, verify=False)

        with pytest.raises(InvalidAuthTokenError):
            await world.execute(
                CreateEmailVerificationAttemptUseCase,
                CreateEmailVerificationAttemptArgs(),
                as_user=AS_GUEST,
            )

        assert len(world.email_sender.sent) == 1


async def test_a_verified_user_gets_no_code(world: World) -> None:
    """There is nothing left to verify."""
    with pytest.raises(UserEmailAlreadyVerifiedError):
        await world.execute(
            CreateEmailVerificationAttemptUseCase,
            CreateEmailVerificationAttemptArgs(),
        )
