"""Tests for starting an email verification attempt."""

import pytest
from jupiter.framework.base.entity_id import EntityId
from octopon.core.backend_blend import OctoponEmailVerificationStrategy
from octopon.core.common.email_address import EmailAddress
from octopon.core.env import Env
from octopon.core.testing.config import make_global_properties
from octopon.core.testing.world import MakeWorld, World
from octopon.core.users.root import UserEmailAlreadyVerifiedError
from octopon.core.users.sub.email_verification.root import (
    ATTEMPT_RATE_LIMIT_WINDOW_MINS,
    MAX_ATTEMPTS_PER_HOUR,
    EmailVerificationAttempt,
    TooManyEmailVerificationAttemptsError,
)
from octopon.core.users.sub.email_verification.service.create_email_verification_attempt import (
    CreateEmailVerificationAttemptService,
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


async def _create(world: World, user_ref_id: EntityId, env: Env = Env.STAGING) -> None:
    await CreateEmailVerificationAttemptService(
        world.ports.domain_storage_engine, world.email_sender, env
    ).do_it(world.domain_context(), world.time.get_current_time(), user_ref_id)


async def _attempts(
    world: World, user_ref_id: EntityId
) -> list[EmailVerificationAttempt]:
    async with world.uow() as uow:
        return await uow.get_for(EmailVerificationAttempt).find_all(
            parent_ref_id=user_ref_id
        )


async def test_an_attempt_is_made_and_its_code_emailed(make_world: MakeWorld) -> None:
    """Only the code's hash is kept, and the attempt knows its email went out."""
    async with make_world(global_properties=_VERIFYING) as world:
        bob = await world.sign_up(_BOB, verify=False)

        await _create(world, bob)

        attempts = await _attempts(world, bob)
        newest = max(attempts, key=lambda attempt: attempt.ref_id.as_int())
        assert newest.email_sent
        assert newest.code.check_against(world.email_sender.last_code_to(_BOB))
        assert world.email_sender.sent[-1][0] == _BOB


async def test_a_local_deployment_always_sends_the_same_code(
    make_world: MakeWorld,
) -> None:
    """So a developer can sign up without reading any email."""
    async with make_world(global_properties=_VERIFYING) as world:
        bob = await world.sign_up(_BOB, verify=False)

        await _create(world, bob, env=Env.LOCAL)

        assert world.email_sender.last_code_to(_BOB) == VerificationCodePlain("424242")


async def test_a_verified_user_has_nothing_to_verify(world: World) -> None:
    """No attempt, and no email."""
    with pytest.raises(UserEmailAlreadyVerifiedError):
        await _create(world, world.user_ref_id)

    assert world.email_sender.sent == []


async def test_only_so_many_attempts_an_hour(make_world: MakeWorld) -> None:
    """Signing up made the first; after the limit, the next hour makes room."""
    async with make_world(global_properties=_VERIFYING) as world:
        bob = await world.sign_up(_BOB, verify=False)
        for _ in range(MAX_ATTEMPTS_PER_HOUR - 1):
            await _create(world, bob)
        sent = len(world.email_sender.sent)

        with pytest.raises(TooManyEmailVerificationAttemptsError):
            await _create(world, bob)

        assert len(await _attempts(world, bob)) == MAX_ATTEMPTS_PER_HOUR
        assert len(world.email_sender.sent) == sent
        world.time.advance(minutes=ATTEMPT_RATE_LIMIT_WINDOW_MINS + 1)
        await _create(world, bob)
